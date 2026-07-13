import { CallHandler, ExecutionContext, Injectable, NestInterceptor, Logger } from '@nestjs/common';
import { Observable } from 'rxjs';
import { tap } from 'rxjs/operators';

@Injectable()
export class LoggingInterceptor implements NestInterceptor {
  private readonly logger = new Logger('Gateway');

  intercept(context: ExecutionContext, next: CallHandler): Observable<any> {
    const request = context.switchToHttp().getRequest();
    const requestId = request.requestId || '<no-request-id>';
    const { method, url, body, headers } = request;
    const start = Date.now();

    this.logger.log({ requestId, method, url, body, headers: { 'user-agent': headers['user-agent'] } });

    return next.handle().pipe(
      tap((data) => {
        const ms = Date.now() - start;
        this.logger.log({ requestId, method, url, status: 200, duration: `${ms}ms` });
      }),
    );
  }
}
