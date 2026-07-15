import { HttpException, HttpStatus, BadRequestException, ConflictException, NotFoundException, UnprocessableEntityException } from '@nestjs/common';

export interface ErrorResponse {
  code: string;
  message: string;
  details?: string | object;
}

/**
 * Map backend error messages and database errors to standardized format
 */
export class ErrorHandler {
  /**
   * Handle errors from backend service
   */
  static handleBackendError(error: any): ErrorResponse {
    // Backend returned error in standard format
    if (error?.code && error?.message) {
      return {
        code: error.code,
        message: error.message,
        details: error.details,
      };
    }

    // HTTP error from backend
    if (error?.status && error?.response) {
      const response = error.response;
      if (response.code && response.message) {
        return {
          code: response.code,
          message: response.message,
          details: response.details,
        };
      }
      return {
        code: 'BACKEND_ERROR',
        message: response.message || response.detail || 'Backend service error',
        details: response.details,
      };
    }

    // Fallback
    return {
      code: 'UNKNOWN_ERROR',
      message: error?.message || 'An unknown error occurred',
      details: error?.toString(),
    };
  }

  /**
   * Handle database constraint violations
   */
  static handleDatabaseError(error: any): ErrorResponse {
    const message = error?.message || error?.toString() || '';

    // Unique constraint violation
    if (message.includes('duplicate key') || message.includes('UniqueViolation')) {
      // Extract table and column names
      const tableMatch = message.match(/uq_(\w+)/);
      const table = tableMatch ? tableMatch[1] : 'unknown';
      
      const keyMatch = message.match(/Key \(([\w,\s]+)\)/);
      const keys = keyMatch ? keyMatch[1] : 'unknown fields';

      return {
        code: 'UNIQUE_CONSTRAINT_VIOLATION',
        message: `A record with these values already exists`,
        details: `Duplicate key in ${table}: ${keys}`,
      };
    }

    // Foreign key constraint violation
    if (message.includes('foreign key') || message.includes('ForeignKeyViolation')) {
      return {
        code: 'FOREIGN_KEY_VIOLATION',
        message: 'Cannot perform this operation due to related records',
        details: 'The referenced record does not exist or cannot be deleted',
      };
    }

    // Check constraint violation
    if (message.includes('check constraint') || message.includes('CheckViolation')) {
      return {
        code: 'CHECK_CONSTRAINT_VIOLATION',
        message: 'Invalid value provided',
        details: 'The value violates database constraints',
      };
    }

    // Generic database error
    return {
      code: 'DATABASE_ERROR',
      message: 'Database operation failed',
      details: message,
    };
  }

  /**
   * Handle validation errors
   */
  static handleValidationError(error: any): ErrorResponse {
    if (error?.response?.message) {
      const msg = error.response.message;
      return {
        code: 'VALIDATION_ERROR',
        message: Array.isArray(msg) ? msg[0] : msg,
        details: Array.isArray(msg) ? msg : undefined,
      };
    }

    return {
      code: 'VALIDATION_ERROR',
      message: 'Invalid input provided',
      details: error?.message,
    };
  }

  /**
   * Format error response for client
   */
  static formatErrorResponse(code: string, message: string, details?: any): ErrorResponse {
    return {
      code,
      message,
      details,
    };
  }

  /**
   * Determine HTTP status from error code
   */
  static getHttpStatus(code: string): number {
    switch (code) {
      case 'VALIDATION_ERROR':
        return HttpStatus.BAD_REQUEST;
      case 'UNIQUE_CONSTRAINT_VIOLATION':
      case 'CHECK_CONSTRAINT_VIOLATION':
        return HttpStatus.CONFLICT;
      case 'FOREIGN_KEY_VIOLATION':
        return HttpStatus.BAD_REQUEST;
      case 'NOT_FOUND':
        return HttpStatus.NOT_FOUND;
      case 'UNAUTHORIZED':
        return HttpStatus.UNAUTHORIZED;
      case 'FORBIDDEN':
        return HttpStatus.FORBIDDEN;
      case 'ALREADY_DEPLOYED':
      case 'INVALID_PROMOTION':
        return HttpStatus.BAD_REQUEST;
      default:
        return HttpStatus.INTERNAL_SERVER_ERROR;
    }
  }
}
