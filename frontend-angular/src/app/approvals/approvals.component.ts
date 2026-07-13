import { Component, OnInit } from '@angular/core';
import { ApiService } from '../api.service';

@Component({
  selector: 'app-approvals',
  template: `
    <div class="page">
      <section class="page-header">
        <div>
          <h1>Approvals</h1>
          <p>Submit approval decisions and review approval history.</p>
        </div>
      </section>

      <section class="card form-card">
        <h2>Approval request</h2>
        <form (ngSubmit)="submitApproval()" #approvalForm="ngForm" class="form-grid">
          <label class="field">
            <span>Release ID</span>
            <input name="release_id" type="number" [(ngModel)]="approval.release_id" required />
          </label>

          <label class="field">
            <span>Approver Email</span>
            <input name="approver_email" [(ngModel)]="approval.approver_email" required />
          </label>

          <label class="field">
            <span>Outcome</span>
            <select name="outcome" [(ngModel)]="approval.outcome" required>
              <option value="APPROVE">APPROVE</option>
              <option value="REJECT">REJECT</option>
            </select>
          </label>

          <label class="field full-width">
            <span>Notes</span>
            <textarea name="notes" [(ngModel)]="approval.notes" rows="4"></textarea>
          </label>

          <div class="form-actions">
            <button type="submit" class="btn btn-primary" [disabled]="approvalForm.invalid">Submit approval</button>
            <button type="button" class="btn btn-secondary" (click)="loadApprovals()">Refresh list</button>
          </div>
        </form>
      </section>

      <section class="card table-card">
        <h2>Approval history</h2>
        <div *ngIf="!approvals.length" class="empty-state">No approvals recorded yet.</div>
        <ul class="list" *ngIf="approvals.length">
          <li class="list-item" *ngFor="let approval of approvals">
            <div>
              <strong>Release {{ approval.release_id }}</strong>
              <div class="meta">{{ approval.approver_email }}</div>
            </div>
            <div class="meta">{{ approval.outcome }}</div>
          </li>
        </ul>
      </section>
    </div>
  `,
})
export class ApprovalsComponent implements OnInit {
  approvals: any[] = [];
  approval = { release_id: null, approver_email: '', outcome: 'APPROVE', notes: '' };

  constructor(private apiService: ApiService) {}

  ngOnInit() {
    this.loadApprovals();
  }

  loadApprovals() {
    this.apiService.getApprovals().subscribe((data) => {
      this.approvals = data;
    });
  }

  submitApproval() {
    this.apiService.approveRelease(this.approval.release_id, this.approval).subscribe({
      next: () => {
        this.approval = { release_id: null, approver_email: '', outcome: 'APPROVE', notes: '' };
        this.loadApprovals();
      },
      error: (error) => {
        console.error('Approval failed', error);
      },
    });
  }
}
