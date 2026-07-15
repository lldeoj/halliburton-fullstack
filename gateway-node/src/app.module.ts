import { Module } from '@nestjs/common';
import { APP_FILTER } from '@nestjs/core';
import { GatewayModule } from './gateway/gateway.module';
import { GlobalExceptionFilter } from './gateway/global-exception.filter';

@Module({
  imports: [GatewayModule],
  providers: [
    {
      provide: APP_FILTER,
      useClass: GlobalExceptionFilter,
    },
  ],
})
export class AppModule {}
