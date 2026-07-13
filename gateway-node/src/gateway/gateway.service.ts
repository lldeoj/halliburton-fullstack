import { Injectable, HttpException, HttpStatus } from '@nestjs/common';
import axios, { AxiosRequestConfig } from 'axios';

@Injectable()
export class GatewayService {
  private readonly backendUrl = process.env.BACKEND_URL || 'http://app:8000';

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
}
