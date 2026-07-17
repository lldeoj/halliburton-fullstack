import { Component } from '@angular/core';
import { Router } from '@angular/router';
import { ApiService } from '../api.service';

@Component({
  selector: 'app-login',
  template: `
    <div class="login-screen">
      <h2>Login</h2>
      <form (submit)="onSubmit($event)">
        <div>
          <label>Username</label>
          <input name="username" [(ngModel)]="username" required />
        </div>
        <div>
          <label>Password</label>
          <input name="password" type="password" [(ngModel)]="password" required />
        </div>
        <div class="actions">
          <button type="submit">Login</button>
        </div>
        <div *ngIf="error" class="error">{{ error }}</div>
      </form>
    </div>
  `,
  styles: [
    `.login-screen { max-width: 360px; margin: 40px auto; padding: 24px; background: #fff; border-radius: 8px; box-shadow: 0 6px 18px rgba(16,24,40,0.06); }
    .login-screen h2 { margin: 0 0 12px; }
    .login-screen label { display:block; font-size:0.9rem; margin-bottom:6px }
    .login-screen input { width:100%; padding:8px 10px; margin-bottom:12px; border-radius:6px; border:1px solid #e6e9ef }
    .actions { text-align:right }
    .error { color: #b91c1c; margin-top:8px }
    `,
  ],
})
export class LoginComponent {
  username = '';
  password = '';
  error: string | null = null;

  constructor(private api: ApiService, private router: Router) {}

  async onSubmit(e: Event) {
    e.preventDefault();
    this.error = null;
    try {
      const res = await this.api.login(this.username, this.password);
      // set admin mode via stored role
      const role = res?.role || this.api.getRole();
      this.api.setAdminMode(role === 'ADMIN');
      this.router.navigate(['/applications']);
    } catch (err: any) {
      this.error = err?.error?.message || err?.message || 'Login failed';
    }
  }
}
