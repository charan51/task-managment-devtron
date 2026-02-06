import { Injectable, inject } from '@angular/core';
import { ApiService } from '@core/services/api.service';
import {
  AdminDashboard,
  SystemMetrics,
  User,
  UserRole,
  UpdateUserRoleRequest,
  AuditLog,
  AuditLogFilter,
  PaginatedResponse
} from './models/admin-dashboard.model';

@Injectable({ providedIn: 'root' })
export class AdminDashboardService {
  private api = inject(ApiService);
  private basePath = '/api/admindashboard';

  // Base CRUD operations
  getAll() {
    return this.api.get<AdminDashboard[]>(this.basePath);
  }

  getById(id: string) {
    return this.api.get<AdminDashboard>(`${this.basePath}/${id}`);
  }

  create(data: Partial<AdminDashboard>) {
    return this.api.post<AdminDashboard>(this.basePath, data);
  }

  update(id: string, data: Partial<AdminDashboard>) {
    return this.api.put<AdminDashboard>(`${this.basePath}/${id}`, data);
  }

  delete(id: string) {
    return this.api.delete<void>(`${this.basePath}/${id}`);
  }

  // System Metrics
  getSystemMetrics() {
    return this.api.get<SystemMetrics>(`${this.basePath}/metrics`);
  }

  // User Management
  getAllUsers() {
    return this.api.get<User[]>(`${this.basePath}/users`);
  }

  getUserById(userId: string) {
    return this.api.get<User>(`${this.basePath}/users/${userId}`);
  }

  updateUserRole(request: UpdateUserRoleRequest) {
    return this.api.put<User>(
      `${this.basePath}/users/${request.userId}/role`,
      request
    );
  }

  updateUserStatus(userId: string, status: 'active' | 'inactive' | 'suspended') {
    return this.api.put<User>(
      `${this.basePath}/users/${userId}/status`,
      { status }
    );
  }

  // Audit Logs
  getAuditLogs(filter?: AuditLogFilter) {
    const params = this.buildAuditLogParams(filter);
    return this.api.get<PaginatedResponse<AuditLog>>(
      `${this.basePath}/audit-logs`,
      { params }
    );
  }

  getAuditLogById(logId: string) {
    return this.api.get<AuditLog>(`${this.basePath}/audit-logs/${logId}`);
  }

  getUserAuditLogs(userId: string, page = 1, pageSize = 20) {
    return this.api.get<PaginatedResponse<AuditLog>>(
      `${this.basePath}/audit-logs/user/${userId}`,
      { params: { page: page.toString(), pageSize: pageSize.toString() } }
    );
  }

  private buildAuditLogParams(filter?: AuditLogFilter): Record<string, string> {
    if (!filter) return {};

    const params: Record<string, string> = {};
    if (filter.userId) params['userId'] = filter.userId;
    if (filter.action) params['action'] = filter.action;
    if (filter.entityType) params['entityType'] = filter.entityType;
    if (filter.status) params['status'] = filter.status;
    if (filter.startDate) params['startDate'] = filter.startDate.toISOString();
    if (filter.endDate) params['endDate'] = filter.endDate.toISOString();
    if (filter.page) params['page'] = filter.page.toString();
    if (filter.pageSize) params['pageSize'] = filter.pageSize.toString();

    return params;
  }
}