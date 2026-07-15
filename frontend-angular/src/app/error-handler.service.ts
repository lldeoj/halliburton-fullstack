import { Injectable } from '@angular/core';

export interface ErrorResponse {
  code: string;
  message: string;
  details?: string | object;
}

/**
 * Service for parsing and formatting error responses from the API
 */
@Injectable({ providedIn: 'root' })
export class ErrorHandlerService {
  /**
   * Extract error message from various HTTP error formats
   */
  parseError(error: any): ErrorResponse {
    // Already in standard format { code, message, details }
    if (error?.error?.code && error?.error?.message) {
      return {
        code: error.error.code,
        message: error.error.message,
        details: error.error.details,
      };
    }

    // HTTP error with detail string
    if (error?.error?.detail) {
      return {
        code: error.status?.toString() || 'ERROR',
        message: error.error.detail,
      };
    }

    // Standard HTTP error message
    if (error?.message) {
      return {
        code: error.status?.toString() || 'ERROR',
        message: error.message,
      };
    }

    // Fallback
    return {
      code: 'UNKNOWN_ERROR',
      message: 'An unexpected error occurred',
      details: error?.toString(),
    };
  }

  /**
   * Format error for display in UI
   */
  formatForDisplay(error: any): string {
    const parsed = this.parseError(error);
    
    // Build display message
    let message = parsed.message;
    
    // Add code for context if useful
    if (parsed.code && !message.includes(parsed.code)) {
      message = `[${parsed.code}] ${message}`;
    }

    // Add details if available
    if (parsed.details) {
      if (typeof parsed.details === 'string') {
        message += `\n${parsed.details}`;
      } else if (typeof parsed.details === 'object') {
        const detailsStr = JSON.stringify(parsed.details, null, 2);
        message += `\n${detailsStr}`;
      }
    }

    return message;
  }

  /**
   * Get user-friendly message based on error code
   */
  getUserFriendlyMessage(error: any): string {
    const parsed = this.parseError(error);
    
    switch (parsed.code) {
      case 'UNIQUE_CONSTRAINT_VIOLATION':
        return 'This combination already exists. Please use different values.';
      case 'PROMOTION_RULE_VIOLATION':
        return parsed.message || 'Release cannot be promoted at this time.';
      case 'ALREADY_DEPLOYED':
        return 'This release is already deployed.';
      case 'CONFLICT':
        return 'The release was modified by another request. Please refresh and try again.';
      case 'NOT_FOUND':
        return 'The requested resource was not found.';
      case 'VALIDATION_ERROR':
        return parsed.message || 'Invalid input provided.';
      case 'UNAUTHORIZED':
        return 'You are not authorized to perform this action.';
      case 'FORBIDDEN':
        return 'Access to this resource is forbidden.';
      default:
        return parsed.message || 'An error occurred. Please try again.';
    }
  }
}
