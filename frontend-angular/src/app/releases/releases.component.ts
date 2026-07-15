import { Component, OnInit } from '@angular/core';
import { ApiService } from '../api.service';
import { ErrorHandlerService } from '../error-handler.service';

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
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr *ngFor="let release of releases">
                <td>{{ release.id }}</td>
                <td>{{ getApplicationName(release.application_id) }}</td>
                <td>{{ release.version }}</td>
                <td>{{ release.env }}</td>
                <td>{{ release.status }}</td>
                <td>{{ getReleaseScoreValue(release.id) }}</td>
                <td>
                  <button type="button" class="btn btn-sm btn-promote" (click)="promoteRelease(release.id, release.env)">Promote</button>
                </td>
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
  releaseScores: Record<number, number> = {};
  errorMessage = '';
  newRelease = { application_id: null, version: '', env: 'DEV', evidence_url: '' };

  constructor(private apiService: ApiService, private errorHandler: ErrorHandlerService) {}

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
      this.releases.forEach((release) => this.loadReleaseScore(release.id));
    });
  }

  private loadReleaseScore(releaseId: number) {
    this.apiService.getReleaseScore(releaseId).subscribe({
      next: (response) => {
        this.releaseScores[releaseId] = response?.score ?? 0;
      },
      error: () => {
        this.releaseScores[releaseId] = 0;
      },
    });
  }

  getReleaseScoreValue(releaseId: number): string {
    return this.releaseScores[releaseId] !== undefined ? `${this.releaseScores[releaseId]}` : '-';
  }

  getApplicationName(applicationId: number): string {
    const application = this.applications.find((item) => item.id === applicationId);
    return application?.name || `Application ${applicationId}`;
  }

  promoteRelease(releaseId: number, currentEnv: string) {
    let targetEnv = '';
    if (currentEnv === 'DEV') {
      targetEnv = 'PRE-PROD';
    } else if (currentEnv === 'PRE-PROD') {
      targetEnv = 'PROD';
    } else {
      this.errorMessage = 'Cannot promote from this environment';
      return;
    }

    this.apiService.promoteRelease(releaseId, targetEnv).subscribe({
      next: () => {
        this.errorMessage = '';
        this.loadReleases();
      },
      error: (error) => {
        this.errorMessage = this.getErrorMessage(error);
        console.error('Promote failed', error);
      },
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
    return this.errorHandler.getUserFriendlyMessage(error);
  }
}
