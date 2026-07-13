import { CanActivate, ExecutionContext, Injectable, HttpException, HttpStatus } from '@nestjs/common';

interface RateRecord {
  timestamp: number;
  count: number;
}

@Injectable()
export class RateLimitGuard implements CanActivate {
  private readonly store = new Map<string, RateRecord>();
  private readonly limit = 100;
  private readonly window = 60_000;

  canActivate(context: ExecutionContext): boolean {
    const request = context.switchToHttp().getRequest();
    const ip = request.ip || request.connection.remoteAddress || 'unknown';
    const now = Date.now();
    const record = this.store.get(ip) ?? { timestamp: now, count: 0 };

    if (now - record.timestamp > this.window) {
      record.timestamp = now;
      record.count = 0;
    }
    record.count += 1;
    this.store.set(ip, record);

    if (record.count > this.limit) {
      throw new HttpException('Rate limit exceeded', HttpStatus.TOO_MANY_REQUESTS);
    }
    return true;
  }
}
