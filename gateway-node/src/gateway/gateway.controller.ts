import { Body, Controller, Get, HttpException, HttpStatus, Param, Post, Query, Req } from '@nestjs/common';
import { GatewayService } from './gateway.service';
import { CreateApplicationDto } from './dto/create-application.dto';
import { CreateReleaseDto } from './dto/create-release.dto';
import { ApprovalDto } from './dto/approval.dto';
import { PromoteDto } from './dto/promote.dto';
import { LoginDto } from './dto/login.dto';
import { Request } from 'express';

@Controller()
export class GatewayController {
  constructor(private readonly gatewayService: GatewayService) {}

  private buildForwardHeaders(req: Request): Record<string, string | undefined> {
    const headers: Record<string, string | undefined> = {};
    const xToken = req.header('X-TOKEN') ?? req.header('x-token');
    const xUserRole = req.header('x-user-role');
    const idempotencyKey = req.header('Idempotency-Key');

    if (xToken) {
      headers['X-TOKEN'] = xToken;
    }
    if (xUserRole) {
      headers['x-user-role'] = xUserRole;
    }
    if (idempotencyKey) {
      headers['Idempotency-Key'] = idempotencyKey;
    }
    return headers;
  }

  @Post('auth/login')
  async login(@Body() body: LoginDto, @Req() req: Request) {
    // use the raw request body (req.body) to avoid issues with transformed DTO instances
    return this.gatewayService.proxyToTokenService('/auth/login', 'POST', req.body);
  }

  @Post('applications')
  async createApplication(@Body() body: CreateApplicationDto, @Req() req: Request) {
    return this.gatewayService.proxyToBackend('/api/applications', 'POST', body, this.buildForwardHeaders(req));
  }

  @Post('releases')
  async createRelease(@Body() body: CreateReleaseDto, @Req() req: Request) {
    return this.gatewayService.proxyToBackend('/api/releases', 'POST', body, this.buildForwardHeaders(req));
  }

  @Get('applications')
  async getApplications(@Req() req: Request) {
    return this.gatewayService.proxyToBackend('/api/applications', 'GET', undefined, this.buildForwardHeaders(req));
  }

  @Get('releases')
  async getReleases(@Req() req: Request) {
    return this.gatewayService.proxyToBackend('/api/releases', 'GET', undefined, this.buildForwardHeaders(req));
  }

  @Get('approvals')
  async getApprovals(@Req() req: Request) {
    return this.gatewayService.proxyToBackend('/api/approvals', 'GET', undefined, this.buildForwardHeaders(req));
  }

  @Post('releases/:id/approve')
  async approveRelease(@Param('id') id: string, @Body() body: ApprovalDto, @Req() req: Request) {
    return this.gatewayService.proxyToBackend(`/api/releases/${id}/approve`, 'POST', body, this.buildForwardHeaders(req));
  }

  @Post('releases/:id/promote')
  async promoteRelease(@Param('id') id: string, @Body() body: PromoteDto, @Req() req: Request) {
    const targetEnv = body.target_env;
    const headers = this.buildForwardHeaders(req);

    const result = await this.gatewayService.proxyToBackend(`/api/releases/${id}/promote`, 'POST', body, headers);

    if (targetEnv === 'PROD') {
      const scoreResponse = await this.gatewayService.proxyToBackend(`/api/releases/${id}/score`, 'GET', undefined, headers);
      const score = scoreResponse.score ?? 0;
      if (score < 60) {
        throw new HttpException('Promotion blocked: evidence score below policy', HttpStatus.BAD_REQUEST);
      }
    }

    return result;
  }

  @Get('releases/:id/score')
  async score(@Param('id') id: string, @Req() req: Request) {
    return this.gatewayService.proxyToBackend(`/api/releases/${id}/score`, 'GET', undefined, this.buildForwardHeaders(req));
  }

  @Get('audit')
  async audit(@Req() req: Request, @Query('actor') actor?: string, @Query('action') action?: string, @Query('entity') entity?: string) {
    return this.gatewayService.proxyToBackend('/api/audit', 'GET', undefined, this.buildForwardHeaders(req), { actor, action, entity });
  }
}
