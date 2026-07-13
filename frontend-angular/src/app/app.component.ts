import { Component } from '@angular/core';
import { ApiService } from './api.service';

@Component({
  selector: 'app-root',
  template: `
    <div class="layout">
      <header>
        <div class="brand">
          <span class="logo">HM</span>
          <div>
            <h1>Halliburton Release Manager</h1>
            <p>Frontend + gateway + backend</p>
          </div>
        </div>

        <nav>
          <a routerLink="/applications" routerLinkActive="active">Applications</a>
          <a routerLink="/releases" routerLinkActive="active">Releases</a>
          <a routerLink="/approvals" routerLinkActive="active">Approvals</a>
          <a routerLink="/audit" routerLinkActive="active">Audit</a>
        </nav>

        <button class="admin-button" (click)="toggleAdmin()">
          ADMIN {{ isAdmin ? 'ON' : 'OFF' }}
        </button>
      </header>

      <main>
        <router-outlet></router-outlet>
      </main>
    </div>
  `,
  styles: [
    `:host { display: block; min-height: 100vh; background: #f4f7fb; color: #1f2937; font-family: Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }
    .layout { max-width: 1200px; margin: 0 auto; }
    header { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 16px; padding: 20px 24px; background: #1e293b; color: #fff; border-bottom: 1px solid rgba(255,255,255,0.08); }
    .brand { display: flex; align-items: center; gap: 16px; }
    .logo { width: 44px; height: 44px; display: inline-flex; align-items: center; justify-content: center; border-radius: 12px; background: #38bdf8; font-weight: 700; font-size: 1rem; color: #0f172a; }
    .brand h1 { margin: 0; font-size: 1.1rem; letter-spacing: 0.02em; }
    .brand p { margin: 2px 0 0; font-size: 0.9rem; color: rgba(255,255,255,0.72); }
    nav { display: flex; flex-wrap: wrap; gap: 12px; }
    nav a { color: rgba(255,255,255,0.82); text-decoration: none; padding: 10px 14px; border-radius: 10px; transition: background 0.2s, color 0.2s; }
    nav a.active, nav a:hover { background: rgba(255,255,255,0.12); color: #fff; }
    .admin-button { padding: 10px 16px; background: #22c55e; border: none; border-radius: 10px; color: #0f172a; font-weight: 700; cursor: pointer; transition: transform 0.2s; }
    .admin-button:hover { transform: translateY(-1px); background: #16a34a; }
    main { padding: 24px; }
    @media (max-width: 760px) { header { flex-direction: column; align-items: stretch; } nav { justify-content: center; } }
    `
  ]
})
export class AppComponent {
  isAdmin = false;

  constructor(private apiService: ApiService) {}

  toggleAdmin() {
    this.isAdmin = !this.isAdmin;
    this.apiService.setAdminMode(this.isAdmin);
  }
}
