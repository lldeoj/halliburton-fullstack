import { CanActivate, ExecutionContext, Injectable, HttpException, HttpStatus } from '@nestjs/common';
import * as jwt from 'jsonwebtoken';

const JWT_SECRET = process.env.JWT_SECRET || 'please-change-this-secret-to-a-long-random-value-please-2026-07-16';

@Injectable()
export class RolesGuard implements CanActivate {
  canActivate(context: ExecutionContext): boolean {
    const request = context.switchToHttp().getRequest();
    const path = request.path || '';
    if (path === '/api/auth/login' || path.startsWith('/docs') || path === '/metrics') {
      return true;
    }

    const tokenHeader = request.headers['x-token'];
    const roleHeader = request.headers['x-user-role'];
    const token = typeof tokenHeader === 'string' ? tokenHeader : undefined;
    const role = typeof roleHeader === 'string' ? roleHeader : undefined;

    if (!token) {
      throw new HttpException('X-TOKEN header required', HttpStatus.UNAUTHORIZED);
    }

    let payload: any;
    try {
      payload = jwt.verify(token, JWT_SECRET, { algorithms: ['HS512'] });
    } catch (err) {
      throw new HttpException('Invalid token', HttpStatus.UNAUTHORIZED);
    }

    const tokenRole = typeof payload?.role === 'string' ? payload.role.toLowerCase() : undefined;
    if (role && tokenRole !== role.toLowerCase()) {
      throw new HttpException('Role mismatch with token', HttpStatus.FORBIDDEN);
    }

    const isAuditPath = request.path.startsWith('/api/audit');
    const isApprovePath = request.method === 'POST' && /\/api\/releases\/\d+\/approve$/.test(request.path);

    if ((isAuditPath || isApprovePath) && tokenRole !== 'admin') {
      throw new HttpException('Only Admin Users', HttpStatus.UNAUTHORIZED);
    }

    request.user = { role: tokenRole };
    return true;
  }
}
