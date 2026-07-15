import { CanActivate, ExecutionContext, Injectable, HttpException, HttpStatus } from '@nestjs/common';

@Injectable()
export class RolesGuard implements CanActivate {
  canActivate(context: ExecutionContext): boolean {
    const request = context.switchToHttp().getRequest();
    const roleHeader = request.headers['x-user-role'];
    const role = typeof roleHeader === 'string' ? roleHeader : 'guest';

    const isAuditPath = request.path.startsWith('/api/audit');
    const isApprovePath = request.method === 'POST' && /\/api\/releases\/\d+\/approve$/.test(request.path);

    if ((isAuditPath || isApprovePath) && role !== 'admin') {
      throw new HttpException('Only Admin Users', HttpStatus.UNAUTHORIZED );
    }

    request.user = { role };
    return true;
  }
}
