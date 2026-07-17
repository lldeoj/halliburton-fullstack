import { NgModule } from '@angular/core';
import { BrowserModule } from '@angular/platform-browser';
import { RouterModule } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { AppComponent } from './app.component';
import { ApplicationsComponent } from './applications/applications.component';
import { ReleasesComponent } from './releases/releases.component';
import { ApprovalsComponent } from './approvals/approvals.component';
import { AuditComponent } from './audit/audit.component';
import { LoginComponent } from './login/login.component';
import { HttpClientModule } from '@angular/common/http';
import { ApiService } from './api.service';

@NgModule({
  declarations: [
    AppComponent,
    ApplicationsComponent,
    ReleasesComponent,
    ApprovalsComponent,
    AuditComponent,
    LoginComponent,
  ],
  imports: [
    BrowserModule,
    HttpClientModule,
    FormsModule,
    RouterModule.forRoot([
      { path: '', redirectTo: '/login', pathMatch: 'full' },
      { path: 'login', component: LoginComponent },
      { path: 'applications', component: ApplicationsComponent },
      { path: 'releases', component: ReleasesComponent },
      { path: 'approvals', component: ApprovalsComponent },
      { path: 'audit', component: AuditComponent },
    ]),
  ],
  providers: [ApiService],
  bootstrap: [AppComponent],
})
export class AppModule {}
