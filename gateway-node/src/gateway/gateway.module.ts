import { Module } from '@nestjs/common';
import { APP_GUARD, APP_INTERCEPTOR } from '@nestjs/core';
import { GatewayController } from './gateway.controller';
import { GatewayService } from './gateway.service';
import { RequestIdInterceptor } from './request-id.interceptor';
import { LoggingInterceptor } from './logging.interceptor';
import { RateLimitGuard } from './rate-limit.guard';
import { RolesGuard } from './roles.guard';

@Module({
  controllers: [GatewayController],
  providers: [
    GatewayService,
    {
      provide: APP_INTERCEPTOR,
      useClass: RequestIdInterceptor,
    },
    {
      provide: APP_INTERCEPTOR,
      useClass: LoggingInterceptor,
    },
    {
      provide: APP_GUARD,
      useClass: RateLimitGuard,
    },
    {
      provide: APP_GUARD,
      useClass: RolesGuard,
    },
  ],
})
export class GatewayModule {}
