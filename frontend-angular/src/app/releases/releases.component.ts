import { Component, OnInit } from '@angular/core';
import { ApiService } from '../api.service';

@Component({
  selector: 'app-releases',
  template: `
    <div class="page">
      <section class="page-header">
        <div>
          <h1>Releases</h1>
          <p>Track release entries, create new versions and review status.</p>
        </div>
      </section>

      <section class="card form-card">
        <h2>Create Release</h2>
        <div *ngIf="errorMessage" class="alert alert-error">{{ errorMessage }}</div>
        <form (ngSubmit)="createRelease()" #releaseForm="ngForm" class="form-grid">
          <label class="field">
            <span>Application</span>
            <select name="application_id" [(ngModel)]="newRelease.application_id" required>
              <option [ngValue]="null" disabled>Select an application</option>
              <option *ngFor="let application of applications" [ngValue]="application.id">
                {{ application.name }}
              </option>
            </select>
          </label>

          <label class="field">
            <span>Version</span>
            <input name="version" [(ngModel)]="newRelease.version" required />
          </label>

          <label class="field">
            <span>Environment</span>
            <select name="env" [(ngModel)]="newRelease.env" required>
              <option value="DEV">DEV</option>
              <option value="PRE-PROD">PRE-PROD</option>
              <option value="PROD">PROD</option>
            </select>
          </label>

          <label class="field">
            <span>Evidence URL</span>
            <input name="evidence_url" [(ngModel)]="newRelease.evidence_url" placeholder="https://example.com/report" />
          </label>

          <div class="form-actions">
            <button type="submit" class="btn btn-primary" [disabled]="releaseForm.invalid">Create release</button>
            <button type="button" class="btn btn-secondary" (click)="loadReleases()">Refresh list</button>
          </div>
        </form>
      </section>

      <section class="card table-card">
        <h2>Release history</h2>
        <div *ngIf="!releases.length" class="empty-state">No releases found yet.</div>
        <div class="table-responsive" *ngIf="releases.length">
          <table class="table">
            <thead>
              <tr>
                <th>ID</th>
                <th>App</th>
                <th>Version</th>
                <th>Env</th>
                <th>Status</th>
                <th>Score</th>
              </tr>
            </thead>
            <tbody>
              <tr *ngFor="let release of releases">
                <td>{{ release.id }}</td>
                <td>{{ release.application_id }}</td>
                <td>{{ release.version }}</td>
                <td>{{ release.env }}</td>
                <td>{{ release.status }}</td>
                <td>{{ release.score || '-' }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
    </div>
  `,
})
export class ReleasesComponent implements OnInit {
  releases: any[] = [];
  applications: any[] = [];
  errorMessage = '';
  newRelease = { application_id: null, version: '', env: 'DEV', evidence_url: '' };

  constructor(private apiService: ApiService) {}

  ngOnInit() {
    this.loadApplications();
    this.loadReleases();
  }

  loadApplications() {
    this.apiService.getApplications().subscribe((data) => {
      this.applications = data;
    });
  }

  loadReleases() {
    this.apiService.getReleases().subscribe((data) => {
      this.releases = data;
    });
  }

  createRelease() {
    this.errorMessage = '';

    this.apiService.createRelease(this.newRelease).subscribe({
      next: () => {
        this.newRelease = { application_id: null, version: '', env: 'DEV', evidence_url: '' };
        this.loadReleases();
      },
      error: (error) => {
        this.errorMessage = this.getErrorMessage(error);
        console.error('Create release failed', error);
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
