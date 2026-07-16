import { NestFactory } from '@nestjs/core';
import { AppModule } from './app.module';
import { Logger, ValidationPipe } from '@nestjs/common';
import { DocumentBuilder, SwaggerModule } from '@nestjs/swagger';
import { Request, Response } from 'express';

let requestCount = 0;
const routeMetrics = new Map<string, { count: number; totalMs: number }>();

async function bootstrap() {
  const app = await NestFactory.create(AppModule, { logger: ['error', 'warn', 'log'] });
  app.setGlobalPrefix('api');
  app.useGlobalPipes(new ValidationPipe({ transform: true, whitelist: true }));
  app.enableCors();
  app.enableShutdownHooks();

  const config = new DocumentBuilder()
    .setTitle('Gateway API')
    .setDescription('Gateway for releases, applications, approvals and promotions')
    .setVersion('1.0')
    .build();

  const document = SwaggerModule.createDocument(app, config);
  SwaggerModule.setup('docs', app, document);

  app.use((req: Request, res: Response, next: () => void) => {
    requestCount += 1;
    const start = Date.now();
    res.on('finish', () => {
      const route = req.route?.path || req.path || 'unknown';
      const durationMs = Date.now() - start;
      const entry = routeMetrics.get(route) || { count: 0, totalMs: 0 };
      entry.count += 1;
      entry.totalMs += durationMs;
      routeMetrics.set(route, entry);
    });
    next();
  });

  app.use('/metrics', (_req: Request, res: Response) => {
    const lines = [
      '# HELP gateway_http_requests_total Total HTTP requests',
      '# TYPE gateway_http_requests_total counter',
      `gateway_http_requests_total ${requestCount}`,
      '# HELP gateway_route_requests_total Requests by route',
      '# TYPE gateway_route_requests_total counter',
    ];
    for (const [route, entry] of routeMetrics.entries()) {
      lines.push(`gateway_route_requests_total{route="${route}"} ${entry.count}`);
    }
    lines.push('# HELP gateway_route_duration_ms_total Total response time by route');
    lines.push('# TYPE gateway_route_duration_ms_total counter');
    for (const [route, entry] of routeMetrics.entries()) {
      lines.push(`gateway_route_duration_ms_total{route="${route}"} ${entry.totalMs}`);
    }
    res.type('text/plain').send(lines.join('\n') + '\n');
  });

  await app.listen(3000);
  Logger.log('Gateway running on http://0.0.0.0:3000/api');
  Logger.log('Swagger available at http://localhost:3000/docs');
}

bootstrap();
