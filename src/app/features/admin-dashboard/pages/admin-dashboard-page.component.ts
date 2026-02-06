import { Component, inject, signal, computed, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Router } from '@angular/router';
import { AdminDashboardService } from '../admin-dashboard.service';
import { SystemMetrics, User, UserRole } from '../models/admin-dashboard.model';

@Component({
  selector: 'app-admin-dashboard-page',
  standalone: true,
  imports: [CommonModule, RouterModule],
  template: `
    <div class="min-h-screen bg-gray-50">
      <!-- Header -->
      <div class="bg-white shadow">
        <div class="container mx-auto px-4 py-6">
          <div class="flex items-center justify-between">
            <div>
              <h1 class="text-3xl font-bold text-gray-900">Admin Dashboard</h1>
              <p class="mt-1 text-sm text-gray-500">System overview and management</p>
            </div>
            <button
              (click)="refreshMetrics()"
              [disabled]="loading()"
              class="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              <span class="flex items-center gap-2">
                <svg class="w-4 h-4" [class.animate-spin]="loading()" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
                </svg>
                Refresh
              </span>
            </button>
          </div>
        </div>
      </div>

      <div class="container mx-auto px-4 py-8">
        <!-- Loading State -->
        @if (loading() && !metrics()) {
          <div class="flex items-center justify-center py-12">
            <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
          </div>
        }

        <!-- Error State -->
        @if (error()) {
          <div class="bg-red-50 border border-red-200 rounded-lg p-4 mb-6">
            <div class="flex items-start">
              <svg class="w-5 h-5 text-red-600 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd" />
              </svg>
              <div class="ml-3">
                <h3 class="text-sm font-medium text-red-800">Error loading dashboard</h3>
                <p class="mt-1 text-sm text-red-700">{{ error() }}</p>
              </div>
            </div>
          </div>
        }

        <!-- System Metrics -->
        @if (metrics()) {
          <div class="mb-8">
            <h2 class="text-xl font-semibold text-gray-900 mb-4">System Metrics</h2>
            <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              <!-- Total Users -->
              <div class="bg-white rounded-lg shadow p-6">
                <div class="flex items-center justify-between">
                  <div>
                    <p class="text-sm font-medium text-gray-600">Total Users</p>
                    <p class="mt-2 text-3xl font-bold text-gray-900">{{ metrics()!.totalUsers }}</p>
                  </div>
                  <div class="p-3 bg-blue-100 rounded-full">
                    <svg class="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z" />
                    </svg>
                  </div>
                </div>
              </div>

              <!-- Active Users -->
              <div class="bg-white rounded-lg shadow p-6">
                <div class="flex items-center justify-between">
                  <div>
                    <p class="text-sm font-medium text-gray-600">Active Users</p>
                    <p class="mt-2 text-3xl font-bold text-gray-900">{{ metrics()!.activeUsers }}</p>
                  </div>
                  <div class="p-3 bg-green-100 rounded-full">
                    <svg class="w-6 h-6 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                    </svg>
                  </div>
                </div>
              </div>

              <!-- Active Sessions -->
              <div class="bg-white rounded-lg shadow p-6">
                <div class="flex items-center justify-between">
                  <div>
                    <p class="text-sm font-medium text-gray-600">Active Sessions</p>
                    <p class="mt-2 text-3xl font-bold text-gray-900">{{ metrics()!.activeSessions }}</p>
                  </div>
                  <div class="p-3 bg-purple-100 rounded-full">
                    <svg class="w-6 h-6 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                    </svg>
                  </div>
                </div>
              </div>

              <!-- System Health -->
              <div class="bg-white rounded-lg shadow p-6">
                <div class="flex items-center justify-between">
                  <div>
                    <p class="text-sm font-medium text-gray-600">System Health</p>
                    <p class="mt-2 text-lg font-bold" [ngClass]="{
                      'text-green-600': metrics()!.systemHealth.status === 'healthy',
                      'text-yellow-600': metrics()!.systemHealth.status === 'warning',
                      'text-red-600': metrics()!.systemHealth.status === 'critical'
                    }">
                      {{ metrics()!.systemHealth.status | titlecase }}
                    </p>
                  </div>
                  <div class="p-3 rounded-full" [ngClass]="{
                    'bg-green-100': metrics()!.systemHealth.status === 'healthy',
                    'bg-yellow-100': metrics()!.systemHealth.status === 'warning',
                    'bg-red-100': metrics()!.systemHealth.status === 'critical'
                  }">
                    <svg class="w-6 h-6" [ngClass]="{
                      'text-green-600': metrics()!.systemHealth.status === 'healthy',
                      'text-yellow-600': metrics()!.systemHealth.status === 'warning',
                      'text-red-600': metrics()!.systemHealth.status === 'critical'
                    }" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
                    </svg>
                  </div>
                </div>
              </div>
            </div>

            <!-- System Resources -->
            <div class="mt-6 bg-white rounded-lg shadow p-6">
              <h3 class="text-lg font-semibold text-gray-900 mb-4">System Resources</h3>
              <div class="space-y-4">
                <!-- CPU Usage -->
                <div>
                  <div class="flex items-center justify-between mb-2">
                    <span class="text-sm font-medium text-gray-700">CPU Usage</span>
                    <span class="text-sm font-semibold text-gray-900">{{ metrics()!.cpuUsage }}%</span>
                  </div>
                  <div class="w-full bg-gray-200 rounded-full h-2">
                    <div class="h-2 rounded-full transition-all" 
                         [style.width.%]="metrics()!.cpuUsage"
                         [ngClass]="{
                           'bg-green-500': metrics()!.cpuUsage < 60,
                           'bg-yellow-500': metrics()!.cpuUsage >= 60 && metrics()!.cpuUsage < 80,
                           'bg-red-500': metrics()!.cpuUsage >= 80
                         }">
                    </div>
                  </div>
                </div>

                <!-- Memory Usage -->
                <div>
                  <div class="flex items-center justify-between mb-2">
                    <span class="text-sm font-medium text-gray-700">Memory Usage</span>
                    <span class="text-sm font-semibold text-gray-900">{{ metrics()!.memoryUsage }}%</span>
                  </div>
                  <div class="w-full bg-gray-200 rounded-full h-2">
                    <div class="h-2 rounded-full transition-all" 
                         [style.width.%]="metrics()!.memoryUsage"
                         [ngClass]="{
                           'bg-green-500': metrics()!.memoryUsage < 60,
                           'bg-yellow-500': metrics()!.memoryUsage >= 60 && metrics()!.memoryUsage < 80,
                           'bg-red-500': metrics()!.memoryUsage >= 80
                         }">
                    </div>
                  </div>
                </div>

                <!-- Disk Usage -->
                <div>
                  <div class="flex items-center justify-between mb-2">
                    <span class="text-sm font-medium text-gray-700">Disk Usage</span>
                    <span class="text-sm font-semibold text-gray-900">{{ metrics()!.diskUsage }}%</span>
                  </div>
                  <div class="w-full bg-gray-200 rounded-full h-2">
                    <div class="h-2 rounded-full transition-all" 
                         [style.width.%]="metrics()!.diskUsage"
                         [ngClass]="{
                           'bg-green-500': metrics()!.diskUsage < 60,
                           'bg-yellow-500': metrics()!.diskUsage >= 60 && metrics()!.diskUsage < 80,
                           'bg-red-500': metrics()!.diskUsage >= 80
                         }">
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        }

        <!-- Quick Actions -->
        <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
          <button
            (click)="navigateToUserManagement()"
            class="bg-white rounded-lg shadow p-6 hover:shadow-lg transition-shadow text-left group"
          >
            <div class="flex items-center justify-between">
              <div>
                <h3 class="text-lg font-semibold text-gray-900 group-hover:text-blue-600 transition-colors">User Management</h3>
                <p class="mt-1 text-sm text-gray-500">Manage users and assign roles</p>
              </div>
              <svg class="w-6 h-6 text-gray-400 group-hover:text-blue-600 transition-colors" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7" />
              </svg>
            </div>
          </button>

          <button
            (click)="navigateToAuditLogs()"
            class="bg-white rounded-lg shadow p-6 hover:shadow-lg transition-shadow text-left group"
          >
            <div class="flex items-center justify-between">
              <div>
                <h3 class="text-lg font-semibold text-gray-900 group-hover:text-blue-600 transition-colors">Audit Logs</h3>
                <p class="mt-1 text-sm text-gray-500">View system activity logs</p>
              </div>
              <svg class="w-6 h-6 text-gray-400 group-hover:text-blue-600 transition-colors" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7" />
              </svg>
            </div>
          </button>

          <button
            (click)="refreshMetrics()"
            class="bg-white rounded-lg shadow p-6 hover:shadow-lg transition-shadow text-left group"
          >
            <div class="flex items-center justify-between">
              <div>
                <h3 class="text-lg font-semibold text-gray-900 group-hover:text-blue-600 transition-colors">System Settings</h3>
                <p class="mt-1 text-sm text-gray-500">Configure system parameters</p>
              </div>
              <svg class="w-6 h-6 text-gray-400 group-hover:text-blue-600 transition-colors" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7" />
              </svg>
            </div>
          </button>
        </div>
      </div>
    </div>
  `,
  styles: [`
    :host {
      display: block;
    }
  `]
})
export class AdminDashboardPageComponent implements OnInit {
  private service = inject(AdminDashboardService);
  private router = inject(Router);

  metrics = signal<SystemMetrics | null>(null);
  loading = signal(false);
  error = signal<string | null>(null);

  async ngOnInit() {
    await this.loadMetrics();
  }

  async loadMetrics() {
    this.loading.set(true);
    this.error.set(null);
    try {
      const data = await this.service.getSystemMetrics();
      this.metrics.set(data);
    } catch (err: any) {
      this.error.set(err.message || 'Failed to load system metrics');
    } finally {
      this.loading.set(false);
    }
  }

  async refreshMetrics() {
    await this.loadMetrics();
  }

  navigateToUserManagement() {
    this.router.navigate(['/admin-dashboard/users']);
  }

  navigateToAuditLogs() {
    this.router.navigate(['/admin-dashboard/audit-logs']);
  }
}