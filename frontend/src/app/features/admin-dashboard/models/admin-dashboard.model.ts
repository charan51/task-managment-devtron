export interface AdminDashboard {
  id: string;
  createdAt: Date;
  updatedAt: Date;
}

export interface SystemMetrics {
  totalUsers: number;
  activeUsers: number;
  activeSessions: number;
  systemHealth: SystemHealth;
  cpuUsage: number;
  memoryUsage: number;
  diskUsage: number;
  uptime: number;
}

export interface SystemHealth {
  status: 'healthy' | 'warning' | 'critical';
  message: string;
  lastChecked: Date;
}

export interface User {
  id: string;
  email: string;
  firstName: string;
  lastName: string;
  role: UserRole;
  status: 'active' | 'inactive' | 'suspended';
  lastLogin?: Date;
  createdAt: Date;
  updatedAt: Date;
}

export enum UserRole {
  Admin = 'Admin',
  Manager = 'Manager',
  User = 'User'
}

export interface UpdateUserRoleRequest {
  userId: string;
  newRole: UserRole;
  reason?: string;
}

export interface AuditLog {
  id: string;
  userId: string;
  userName: string;
  action: string;
  entityType: string;
  entityId: string;
  changes?: Record<string, any>;
  ipAddress: string;
  userAgent: string;
  timestamp: Date;
  status: 'success' | 'failure';
  errorMessage?: string;
}

export interface AuditLogFilter {
  userId?: string;
  action?: string;
  entityType?: string;
  startDate?: Date;
  endDate?: Date;
  status?: 'success' | 'failure';
  page?: number;
  pageSize?: number;
}

export interface PaginatedResponse<T> {
  data: T[];
  total: number;
  page: number;
  pageSize: number;
  totalPages: number;
}