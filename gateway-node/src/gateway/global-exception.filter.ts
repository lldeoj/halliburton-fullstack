import { ExceptionFilter, Catch, ArgumentsHost, HttpException, HttpStatus } from '@nestjs/common';
import { Response } from 'express';
import { ErrorHandler, ErrorResponse } from './error-handler';

@Catch()
export class GlobalExceptionFilter implements ExceptionFilter {
  catch(exception: any, host: ArgumentsHost) {
    const ctx = host.switchToHttp();
    const response = ctx.getResponse<Response>();
    const request = ctx.getRequest();

    let status: number;
    let errorResponse: ErrorResponse;

    // Handle database errors
    if (exception?.code === 'ER_DUP_ENTRY' || exception?.code === 'UniqueViolation' || exception?.message?.includes('duplicate key')) {
      errorResponse = ErrorHandler.handleDatabaseError(exception);
      status = ErrorHandler.getHttpStatus(errorResponse.code);
    }
    // Handle backend HTTP errors
    else if (exception?.status) {
      errorResponse = ErrorHandler.handleBackendError(exception);
      status = exception.status || ErrorHandler.getHttpStatus(errorResponse.code);
    }
    // Handle NestJS validation errors
    else if (exception instanceof HttpException) {
      const exceptionResponse = exception.getResponse();
      if (typeof exceptionResponse === 'object' && 'message' in exceptionResponse) {
        errorResponse = ErrorHandler.handleValidationError(exception);
      } else {
        errorResponse = {
          code: exception.name,
          message: exception.message,
        };
      }
      status = exception.getStatus();
    }
    // Handle generic errors
    else {
      const message = exception?.message || 'An unknown error occurred';
      if (message.includes('duplicate key') || message.includes('UniqueViolation')) {
        errorResponse = ErrorHandler.handleDatabaseError(exception);
        status = ErrorHandler.getHttpStatus(errorResponse.code);
      } else {
        errorResponse = {
          code: 'INTERNAL_SERVER_ERROR',
          message,
          details: process.env.NODE_ENV === 'development' ? exception?.stack : undefined,
        };
        status = HttpStatus.INTERNAL_SERVER_ERROR;
      }
    }

    // Log error
    console.error(`[${request.method}] ${request.url}`, {
      code: errorResponse.code,
      message: errorResponse.message,
      details: errorResponse.details,
      timestamp: new Date().toISOString(),
    });

    response.status(status).json(errorResponse);
  }
}
