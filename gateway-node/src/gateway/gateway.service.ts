import { Injectable, HttpException, HttpStatus } from '@nestjs/common';
import axios, { AxiosRequestConfig } from 'axios';

@Injectable()
export class GatewayService {
  private readonly backendUrl = process.env.BACKEND_URL || 'http://app:8000';
  private readonly tokenServiceUrl = process.env.AUTH_SERVICE_URL || 'http://token-service:8081';

  async proxyToBackend(path: string, method: string, data?: any, headers?: Record<string, string | undefined>, params?: Record<string, string | undefined>) {
    const headersObj = Object.fromEntries(
      Object.entries({
        'Content-Type': 'application/json',
        ...headers,
      }).filter(([, value]) => value !== undefined),
    );
    const paramsObj = params
      ? Object.fromEntries(Object.entries(params).filter(([, value]) => value !== undefined))
      : undefined;

    const config: AxiosRequestConfig = {
      url: `${this.backendUrl}${path}`,
      method: method as any,
      data,
      headers: headersObj,
      params: paramsObj,
      validateStatus: () => true,
    };

    const response = await axios.request(config);
    if (response.status >= 400) {
      throw new HttpException(response.data?.detail || response.data || 'Backend error', response.status);
    }
    return response.data;
  }

  async proxyToTokenService(path: string, method: string, data?: any, headers?: Record<string, string | undefined>) {
    const headersObj = Object.fromEntries(
      Object.entries({
        'Content-Type': 'application/json',
        ...headers,
      }).filter(([, value]) => value !== undefined),
    );

    const outData = typeof data === 'string' ? data : JSON.stringify(data);
    console.log('[Gateway] Forwarding to token service:', { url: `${this.tokenServiceUrl}${path}`, headers: { 'Content-Type': 'application/json; charset=utf-8', ...headersObj }, data: outData });
    const response = await axios.request({
      url: `${this.tokenServiceUrl}${path}`,
      method: method as any,
      data: outData,
      headers: {
        'Content-Type': 'application/json; charset=utf-8',
        ...headersObj,
      },
      validateStatus: () => true,
    });

    if (response.status >= 400) {
      throw new HttpException(response.data?.message || response.data || 'Token service error', response.status);
    }

    return response.data;
  }
}
