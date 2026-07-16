import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { environment } from '../environments/environment';

@Injectable({ providedIn: 'root' })
export class ApiService {
  private baseUrl = environment.apiUrl;
  private adminMode = false;

  constructor(private http: HttpClient) {}

  setAdminMode(enabled: boolean) {
    this.adminMode = enabled;
  }

  isAdminMode() {
    return this.adminMode;
  }

  private getOptions() {
    let headers = new HttpHeaders();
    if (this.adminMode) {
      headers = headers.set('x-user-role', 'admin');
    }
    return { headers };
  }

  getApplications() {
    return this.http.get<any[]>(`${this.baseUrl}/applications`, this.getOptions());
  }

  createApplication(payload: any) {
    return this.http.post(`${this.baseUrl}/applications`, payload, this.getOptions());
  }

  getReleases() {
    return this.http.get<any[]>(`${this.baseUrl}/releases`, this.getOptions());
  }

  getReleaseScore(releaseId: number) {
    return this.http.get<any>(`${this.baseUrl}/releases/${releaseId}/score`, this.getOptions());
  }

  createRelease(payload: any) {
    return this.http.post(`${this.baseUrl}/releases`, payload, this.getOptions());
  }

  approveRelease(releaseId: number, payload: any) {
    return this.http.post(`${this.baseUrl}/releases/${releaseId}/approve`, payload, this.getOptions());
  }

  promoteRelease(releaseId: number, targetEnv: string) {
    const idempotencyKey = `key_${releaseId}`;
    let headers = new HttpHeaders();
    if (this.adminMode) {
      headers = headers.set('x-user-role', 'admin');
    }
    headers = headers.set('Idempotency-Key', idempotencyKey);
    return this.http.post(
      `${this.baseUrl}/releases/${releaseId}/promote`,
      { target_env: targetEnv },
      { headers }
    );
  }

  getApprovals() {
    return this.http.get<any[]>(`${this.baseUrl}/approvals`, this.getOptions());
  }

  getAudit(filters?: { actor?: string; action?: string; entity?: string; limit?: number }) {
    const params: any = {};
    if (filters?.actor) {
      params.actor = filters.actor;
    }
    if (filters?.action) {
      params.action = filters.action;
    }
    if (filters?.entity) {
      params.entity = filters.entity;
    }
    if (filters?.limit) {
      params.limit = filters.limit;
    }

    return this.http.get<any[]>(`${this.baseUrl}/audit`, { ...this.getOptions(), params });
  }
}
