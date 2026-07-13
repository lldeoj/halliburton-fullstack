import { Component, OnInit } from '@angular/core';
import { ApiService } from '../api.service';

@Component({
  selector: 'app-audit',
  template: `
    <div class="page">
      <section class="page-header">
        <div>
          <h1>Audit</h1>
          <p>Review recent audit logs and track system activity.</p>
        </div>
      </section>

      <section class="card table-card">
        <div class="section-header">
          <h2>Audit trail</h2>
          <button type="button" class="btn btn-secondary" (click)="loadAudit()">Refresh</button>
        </div>

        <div *ngIf="!audit.length" class="empty-state">No audit records found.</div>
        <ul class="list" *ngIf="audit.length">
          <li class="list-item" *ngFor="let item of audit">
            <div>
              <strong>Tela: {{ item.action }}</strong> {{ item.payload ? '• Payload: ' + (item.payload | json) : '' }}
              <div class="meta">{{ item.entity }} • {{ item.environment }} • {{ item.actor }}</div>
            </div>
            <div class="meta">{{ item.timestamp | date:'medium' }}</div>
          </li>
        </ul>
      </section>
    </div>
  `,
})
export class AuditComponent implements OnInit {
  audit: any[] = [];

  constructor(private apiService: ApiService) {}

  ngOnInit() {
    this.loadAudit();
  }

  loadAudit() {
    this.apiService.getAudit().subscribe((data) => {
      this.audit = data;
    });
  }
}
