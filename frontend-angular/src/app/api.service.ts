import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { environment } from '../environments/environment';

@Injectable({ providedIn: 'root' })
export class ApiService {
  private baseUrl = environment.apiUrl;
  private adminMode = false;
  private tokenKey = 'auth_token';
  private roleKey = 'auth_role';

  constructor(private http: HttpClient) {}

  setAdminMode(enabled: boolean) {
    this.adminMode = enabled;
  }

  isAdminMode() {
    return this.adminMode;
  }

  private getOptions() {
    let headers = new HttpHeaders();
    const token = localStorage.getItem(this.tokenKey);
    const role = localStorage.getItem(this.roleKey);
    if (token) {
      headers = headers.set('X-TOKEN', token);
    }
    if (role) {
      headers = headers.set('x-user-role', role.toLowerCase());
    }
    return { headers };
  }

  login(username: string, password: string) {
    // gateway exposes login under the API prefix: /api/auth/login
    return this.http.post<any>(`${this.baseUrl}/auth/login`, { username, password }).toPromise().then(res => {
      if (res?.token) {
        localStorage.setItem(this.tokenKey, res.token);
      }
      if (res?.role) {
        localStorage.setItem(this.roleKey, res.role);
      }
      this.adminMode = (res?.role === 'ADMIN');
      return res;
    });
  }

  logout() {
    localStorage.removeItem(this.tokenKey);
    localStorage.removeItem(this.roleKey);
    this.adminMode = false;
  }

  getRole(): string | null {
    return localStorage.getItem(this.roleKey);
  }

  isLoggedIn(): boolean {
    return !!localStorage.getItem(this.tokenKey);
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
