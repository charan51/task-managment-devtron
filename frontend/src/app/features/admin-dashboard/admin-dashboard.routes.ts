import { Routes } from '@angular/router';
import { authGuard } from '@core/guards/auth.guard';

export const adminDashboardRoutes: Routes = [
  {
    path: '',
    loadComponent: () =>
      import('./pages/admin-dashboard-page.component').then(
        (m) => m.AdminDashboardPageComponent
      ),
    canActivate: [authGuard],
    data: { requiredRole: 'Admin' }
  },
  {
    path: 'users',
    loadComponent: () =>
      import('./pages/user-management-page.component').then(
        (m) => m.UserManagementPageComponent
      ),
    canActivate: [authGuard],
    data: { requiredRole: 'Admin' }
  },
  {
    path: 'audit-logs',
    loadComponent: () =>
      import('./pages/audit-log-page.component').then(
        (m) => m.AuditLogPageComponent
      ),
    canActivate: [authGuard],
    data: { requiredRole: 'Admin' }
  },
];