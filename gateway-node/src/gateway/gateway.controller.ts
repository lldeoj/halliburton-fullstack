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

  @Post('auth/login')
  async login(@Body() body: LoginDto) {
    return this.gatewayService.proxyToTokenService('/auth/login', 'POST', body);
  }

  @Post('applications')
  async createApplication(@Body() body: CreateApplicationDto) {
    return this.gatewayService.proxyToBackend('/api/applications', 'POST', body);
  }

  @Post('releases')
  async createRelease(@Body() body: CreateReleaseDto) {
    return this.gatewayService.proxyToBackend('/api/releases', 'POST', body);
  }

  @Get('applications')
  async getApplications() {
    return this.gatewayService.proxyToBackend('/api/applications', 'GET');
  }

  @Get('releases')
  async getReleases() {
    return this.gatewayService.proxyToBackend('/api/releases', 'GET');
  }

  @Get('approvals')
  async getApprovals() {
    return this.gatewayService.proxyToBackend('/api/approvals', 'GET');
  }

  @Post('releases/:id/approve')
  async approveRelease(@Param('id') id: string, @Body() body: ApprovalDto) {
    return this.gatewayService.proxyToBackend(`/api/releases/${id}/approve`, 'POST', body);
  }

  @Post('releases/:id/promote')
  async promoteRelease(@Param('id') id: string, @Body() body: PromoteDto, @Req() req: Request) {
    const targetEnv = body.target_env;
    const idempotencyKey = req.header('Idempotency-Key');
    const headers: Record<string, string> = {};
    if (typeof idempotencyKey === 'string') {
      headers['Idempotency-Key'] = idempotencyKey;
    }

    const result = await this.gatewayService.proxyToBackend(`/api/releases/${id}/promote`, 'POST', body, headers);

    if (targetEnv === 'PROD') {
      const scoreResponse = await this.gatewayService.proxyToBackend(`/api/releases/${id}/score`, 'GET');
      const score = scoreResponse.score ?? 0;
      if (score < 60) {
        throw new HttpException('Promotion blocked: evidence score below policy', HttpStatus.BAD_REQUEST);
      }
    }

    return result;
  }

  @Get('releases/:id/score')
  async score(@Param('id') id: string) {
    return this.gatewayService.proxyToBackend(`/api/releases/${id}/score`, 'GET');
  }

  @Get('audit')
  async audit(@Query('actor') actor?: string, @Query('action') action?: string, @Query('entity') entity?: string) {
    return this.gatewayService.proxyToBackend('/api/audit', 'GET', undefined, undefined, { actor, action, entity });
  }
}
