import { Component, OnInit } from '@angular/core';
import { ApiService } from '../api.service';

@Component({
  selector: 'app-applications',
  template: `
    <div class="page">
      <section class="page-header">
        <div>
          <h1>Applications</h1>
          <p>Register applications and inspect the current application catalog.</p>
        </div>
      </section>

      <section class="card form-card">
        <h2>New Application</h2>
        <div *ngIf="errorMessage" class="alert alert-error">{{ errorMessage }}</div>
        <form (ngSubmit)="createApplication()" #applicationForm="ngForm" class="form-grid">
          <label class="field">
            <span>Name</span>
            <input name="name" [(ngModel)]="newApplication.name" required />
          </label>

          <label class="field">
            <span>Owner Team</span>
            <input name="owner_team" [(ngModel)]="newApplication.owner_team" />
          </label>

          <label class="field">
            <span>Repo URL</span>
            <input name="repo_url" [(ngModel)]="newApplication.repo_url" placeholder="https://github.com/org/repo" />
          </label>

          <div class="form-actions">
            <button type="submit" class="btn btn-primary" [disabled]="applicationForm.invalid">Create application</button>
            <button type="button" class="btn btn-secondary" (click)="loadApplications()">Refresh list</button>
          </div>
        </form>
      </section>

      <section class="card table-card">
        <h2>Application catalog</h2>
        <div *ngIf="!applications.length" class="empty-state">No applications registered yet.</div>
        <ul class="list" *ngIf="applications.length">
          <li class="list-item" *ngFor="let app of applications">
            <div>
              <strong>{{ app.name }}</strong>
              <div class="meta">{{ app.owner_team || 'No team specified' }}</div>
            </div>
            <div class="meta">{{ app.repo_url || 'No repository URL' }}</div>
          </li>
        </ul>
      </section>
    </div>
  `,
})
export class ApplicationsComponent implements OnInit {
  applications: any[] = [];
  errorMessage = '';
  newApplication = { name: '', owner_team: '', repo_url: '' };

  constructor(private apiService: ApiService) {}

  ngOnInit() {
    this.loadApplications();
  }

  loadApplications() {
    this.apiService.getApplications().subscribe((data) => {
      this.applications = data;
    });
  }

  createApplication() {
    this.errorMessage = '';

    const payload: any = {
      name: this.newApplication.name,
      owner_team: this.newApplication.owner_team || undefined,
    };

    if (this.newApplication.repo_url?.trim()) {
      payload.repo_url = this.newApplication.repo_url.trim();
    }

    this.apiService.createApplication(payload).subscribe({
      next: () => {
        this.newApplication = { name: '', owner_team: '', repo_url: '' };
        this.loadApplications();
      },
      error: (error) => {
        this.errorMessage = this.getErrorMessage(error);
        console.error('Create application failed', error);
      },
    });
  }

  private getErrorMessage(error: any): string {
    if (typeof error?.error === 'string') {
      return error.error;
    }

    if (error?.error?.message) {
      return error.error.message;
    }

    if (error?.message) {
      return error.message;
    }

    return 'An unexpected error occurred.';
  }
}
