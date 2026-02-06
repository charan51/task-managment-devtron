import { Component, inject, signal, computed, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, ActivatedRoute } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { AdminDashboardService } from '../admin-dashboard.service';
import { AuditLog, AuditLogFilter, PaginatedResponse } from '../models/admin-dashboard.model';

@Component({
  selector: 'app-audit-log-page',
  standalone: true,
  imports: [CommonModule, RouterModule, FormsModule],
  template: `
    <div class="min-h-screen bg-gray-50">
      <!-- Header -->
      <div class="bg-white shadow">
        <div class="container mx-auto px-4 py-6">
          <div class="flex items-center justify-between">
            <div>
              <div class="flex items-center gap-3">
                <button
                  routerLink="/admin-dashboard"
                  class="p-2 hover:bg-gray-100 rounded-lg transition-colors"
                >
                  <svg class="w-5 h-5 text-gray-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
                  </svg>
                </button>
                <div>
                  <h1 class="text-3xl font-bold text-gray-900">Audit Logs</h1>
                  <p class="mt-1 text-sm text-gray-500">System activity and user actions</p>
                </div>
              </div>
            </div>
            <button
              (click)="loadLogs()"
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
        <!-- Filters -->
        <div class="bg-white rounded-lg shadow p-4 mb-6">
          <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-2">Action</label>
              <select
                [(ngModel)]="filter.action"
                (ngModelChange)="onFilterChange()"
                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              >
                <option value="">All Actions</option>
                <option value="CREATE">Create</option>
                <option value="UPDATE">Update</option>
                <option value="DELETE">Delete</option>
                <option value="LOGIN">Login</option>
                <option value="LOGOUT">Logout</option>
                <option value="ROLE_CHANGE">Role Change</option>
              </select>
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-2">Entity Type</label>
              <select
                [(ngModel)]="filter.entityType"
                (ngModelChange)="onFilterChange()"
                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              >
                <option value="">All Types</option>
                <option value="User">User</option>
                <option value="Role">Role</option>
                <option value="System">System</option>
              </select>
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-2">Status</label>
              <select
                [(ngModel)]="filter.status"
                (ngModelChange)="onFilterChange()"
                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              >
                <option value="">All Status</option>
                <option value="success">Success</option>
                <option value="failure">Failure</option>
              </select>
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-2">Date Range</label>
              <input
                type="date"
                [(ngModel)]="startDate"
                (ngModelChange)="onDateChange()"
                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>
          </div>
          @if (hasActiveFilters()) {
            <div class="mt-4 flex items-center justify-between">
              <p class="text-sm text-gray-600">{{ response()?.total || 0 }} logs found</p>
              <button
                (click)="clearFilters()"
                class="text-sm text-blue-600 hover:text-blue-800"
              >
                Clear Filters
              </button>
            </div>
          }
        </div>

        <!-- Loading State -->
        @if (loading() && !logs().length) {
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
                <h3 class="text-sm font-medium text-red-800">Error loading audit logs</h3>
                <p class="mt-1 text-sm text-red-700">{{ error() }}</p>
              </div>
            </div>
          </div>
        }

        <!-- Empty State -->
        @if (!loading() && logs().length === 0) {
          <div class="bg-white rounded-lg shadow p-12 text-center">
            <svg class="mx-auto h-12 w-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            <h3 class="mt-4 text-lg font-medium text-gray-900">No audit logs found</h3>
            <p class="mt-2 text-sm text-gray-500">Try adjusting your filter criteria.</p>
          </div>
        }

        <!-- Audit Logs Table -->
        @if (logs().length > 0) {
          <div class="bg-white rounded-lg shadow overflow-hidden">
            <div class="overflow-x-auto">
              <table class="min-w-full divide-y divide-gray-200">
                <thead class="bg-gray-50">
                  <tr>
                    <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Timestamp</th>
                    <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">User</th>
                    <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Action</th>
                    <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Entity</th>
                    <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Status</th>
                    <th class="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">Details</th>
                  </tr>
                </thead>
                <tbody class="bg-white divide-y divide-gray-200">
                  @for (log of logs(); track log.id) {
                    <tr class="hover:bg-gray-50">
                      <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                        {{ log.timestamp | date:'short' }}
                      </td>
                      <td class="px-6 py-4 whitespace-nowrap">
                        <div class="text-sm font-medium text-gray-900">{{ log.userName }}</div>
                        <div class="text-sm text-gray-500">{{ log.ipAddress }}</div>
                      </td>
                      <td class="px-6 py-4 whitespace-nowrap">
                        <span class="px-2 py-1 inline-flex text-xs leading-5 font-semibold rounded-full" [ngClass]="{
                          'bg-green-100 text-green-800': log.action === 'CREATE',
                          'bg-blue-100 text-blue-800': log.action === 'UPDATE',
                          'bg-red-100 text-red-800': log.action === 'DELETE',
                          'bg-purple-100 text-purple-800': log.action === 'LOGIN' || log.action === 'LOGOUT',
                          'bg-yellow-100 text-yellow-800': log.action === 'ROLE_CHANGE'
                        }">
                          {{ log.action }}
                        </span>
                      </td>
                      <td class="px-6 py-4 whitespace-nowrap">
                        <div class="text-sm text-gray-900">{{ log.entityType }}</div>
                        <div class="text-sm text-gray-500">{{ log.entityId }}</div>
                      </td>
                      <td class="px-6 py-4 whitespace-nowrap">
                        <span class="px-2 py-1 inline-flex text-xs leading-5 font-semibold rounded-full" [ngClass]="{
                          'bg-green-100 text-green-800': log.status === 'success',
                          'bg-red-100 text-red-800': log.status === 'failure'
                        }">
                          {{ log.status | titlecase }}
                        </span>
                      </td>
                      <td class="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                        <button
                          (click)="viewLogDetails(log)"
                          class="text-blue-600 hover:text-blue-900"
                        >
                          View Details
                        </button>
                      </td>
                    </tr>
                  }
                </tbody>
              </table>
            </div>

            <!-- Pagination -->
            @if (response() && response()!.totalPages > 1) {
              <div class="bg-white px-4 py-3 flex items-center justify-between border-t border-gray-200 sm:px-6">
                <div class="flex-1 flex justify-between sm:hidden">
                  <button
                    (click)="previousPage()"
                    [disabled]="currentPage() === 1"
                    class="relative inline-flex items-center px-4 py-2 border border-gray-300 text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    Previous
                  </button>
                  <button
                    (click)="nextPage()"
                    [disabled]="currentPage() === response()!.totalPages"
                    class="ml-3 relative inline-flex items-center px-4 py-2 border border-gray-300 text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    Next
                  </button>
                </div>
                <div class="hidden sm:flex-1 sm:flex sm:items-center sm:justify-between">
                  <div>
                    <p class="text-sm text-gray-700">
                      Showing
                      <span class="font-medium">{{ (currentPage() - 1) * pageSize() + 1 }}</span>
                      to
                      <span class="font-medium">{{ Math.min(currentPage() * pageSize(), response()!.total) }}</span>
                      of
                      <span class="font-medium">{{ response()!.total }}</span>
                      results
                    </p>
                  </div>
                  <div>
                    <nav class="relative z-0 inline-flex rounded-md shadow-sm -space-x-px">
                      <button
                        (click)="previousPage()"
                        [disabled]="currentPage() === 1"
                        class="relative inline-flex items-center px-2 py-2 rounded-l-md border border-gray-300 bg-white text-sm font-medium text-gray-500 hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
                      >
                        <span class="sr-only">Previous</span>
                        <svg class="h-5 w-5" fill="currentColor" viewBox="0 0 20 20">
                          <path fill-rule="evenodd" d="M12.707 5.293a1 1 0 010 1.414L9.414 10l3.293 3.293a1 1 0 01-1.414 1.414l-4-4a1 1 0 010-1.414l4-4a1 1 0 011.414 0z" clip-rule="evenodd" />
                        </svg>
                      </button>
                      <span class="relative inline-flex items-center px-4 py-2 border border-gray-300 bg-white text-sm font-medium text-gray-700">
                        Page {{ currentPage() }} of {{ response()!.totalPages }}
                      </span>
                      <button
                        (click)="nextPage()"
                        [disabled]="currentPage() === response()!.totalPages"
                        class="relative inline-flex items-center px-2 py-2 rounded-r-md border border-gray-300 bg-white text-sm font-medium text-gray-500 hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
                      >
                        <span class="sr-only">Next</span>
                        <svg class="h-5 w-5" fill="currentColor" viewBox="0 0 20 20">
                          <path fill-rule="evenodd" d="M7.293 14.707a1 1 0 010-1.414L10.586 10 7.293 6.707a1 1 0 011.414-1.414l4 4a1 1 0 010 1.414l-4 4a1 1 0 01-1.414 0z" clip-rule="evenodd" />
                        </svg>
                      </button>
                    </nav>
                  </div>
                </div>
              </div>
            }
          </div>
        }
      </div>
    </div>

    <!-- Log Details Modal -->
    @if (selectedLog()) {
      <div class="fixed inset-0 bg-gray-500 bg-opacity-75 flex items-center justify-center z-50">
        <div class="bg-white rounded-lg shadow-xl max-w-2xl w-full mx-4 max-h-[90vh] overflow-y-auto">
          <div class="px-6 py-4 border-b border-gray-200 flex items-center justify-between">
            <h3 class="text-lg font-semibold text-gray-900">Audit Log Details</h3>
            <button
              (click)="closeLogDetails()"
              class="text-gray-400 hover:text-gray-600"
            >
              <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>
          <div class="px-6 py-4">
            <dl class="space-y-4">
              <div>
                <dt class="text-sm font-medium text-gray-500">Timestamp</dt>
                <dd class="mt-1 text-sm text-gray-900">{{ selectedLog()!.timestamp | date:'full' }}</dd>
              </div>
              <div>
                <dt class="text-sm font-medium text-gray-500">User</dt>
                <dd class="mt-1 text-sm text-gray-900">{{ selectedLog()!.userName }}</dd>
              </div>
              <div>
                <dt class="text-sm font-medium text-gray-500">Action</dt>
                <dd class="mt-1">
                  <span class="px-2 py-1 inline-flex text-xs leading-5 font-semibold rounded-full" [ngClass]="{
                    'bg-green-100 text-green-800': selectedLog()!.action === 'CREATE',
                    'bg-blue-100 text-blue-800': selectedLog()!.action === 'UPDATE',
                    'bg-red-100 text-red-800': selectedLog()!.action === 'DELETE',
                    'bg-purple-100 text-purple-800': selectedLog()!.action === 'LOGIN' || selectedLog()!.action === 'LOGOUT',
                    'bg-yellow-100 text-yellow-800': selectedLog()!.action === 'ROLE_CHANGE'
                  }">
                    {{ selectedLog()!.action }}
                  </span>
                </dd>
              </div>
              <div>
                <dt class="text-sm font-medium text-gray-500">Entity Type</dt>
                <dd class="mt-1 text-sm text-gray-900">{{ selectedLog()!.entityType }}</dd>
              </div>
              <div>
                <dt class="text-sm font-medium text-gray-500">Entity ID</dt>
                <dd class="mt-1 text-sm text-gray-900 font-mono">{{ selectedLog()!.entityId }}</dd>
              </div>
              <div>
                <dt class="text-sm font-medium text-gray-500">IP Address</dt>
                <dd class="mt-1 text-sm text-gray-900">{{ selectedLog()!.ipAddress }}</dd>
              </div>
              <div>
                <dt class="text-sm font-medium text-gray-500">User Agent</dt>
                <dd class="mt-1 text-sm text-gray-900">{{ selectedLog()!.userAgent }}</dd>
              </div>
              <div>
                <dt class="text-sm font-medium text-gray-500">Status</dt>
                <dd class="mt-1">
                  <span class="px-2 py-1 inline-flex text-xs leading-5 font-semibold rounded-full" [ngClass]="{
                    'bg-green-100 text-green-800': selectedLog()!.status === 'success',
                    'bg-red-100 text-red-800': selectedLog()!.status === 'failure'
                  }">
                    {{ selectedLog()!.status | titlecase }}
                  </span>
                </dd>
              </div>
              @if (selectedLog()!.errorMessage) {
                <div>
                  <dt class="text-sm font-medium text-gray-500">Error Message</dt>
                  <dd class="mt-1 text-sm text-red-600">{{ selectedLog()!.errorMessage }}</dd>
                </div>
              }
              @if (selectedLog()!.changes) {
                <div>
                  <dt class="text-sm font-medium text-gray-500">Changes</dt>
                  <dd class="mt-1">
                    <pre class="text-xs text-gray-900 bg-gray-50 p-3 rounded-lg overflow-x-auto">{{ selectedLog()!.changes | json }}</pre>
                  </dd>
                </div>
              }
            </dl>
          </div>
          <div class="px-6 py-4 bg-gray-50 flex justify-end rounded-b-lg">
            <button
              (click)="closeLogDetails()"
              class="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
            >
              Close
            </button>
          </div>
        </div>
      </div>
    }
  `,
  styles: [`
    :host {
      display: block;
    }
  `]
})
export class AuditLogPageComponent implements OnInit {
  private service = inject(AdminDashboardService);
  private route = inject(ActivatedRoute);

  Math = Math;

  logs = signal<AuditLog[]>([]);
  response = signal<PaginatedResponse<AuditLog> | null>(null);
  loading = signal(false);
  error = signal<string | null>(null);

  filter: AuditLogFilter = {};
  startDate = '';
  currentPage = signal(1);
  pageSize = signal(20);

  selectedLog = signal<AuditLog | null>(null);

  async ngOnInit() {
    // Check for userId query param
    this.route.queryParams.subscribe(params => {
      if (params['userId']) {
        this.filter.userId = params['userId'];
      }
    });

    await this.loadLogs();
  }

  async loadLogs() {
    this.loading.set(true);
    this.error.set(null);
    try {
      this.filter.page = this.currentPage();
      this.filter.pageSize = this.pageSize();

      const data = await this.service.getAuditLogs(this.filter);
      this.response.set(data);
      this.logs.set(data.data);
    } catch (err: any) {
      this.error.set(err.message || 'Failed to load audit logs');
    } finally {
      this.loading.set(false);
    }
  }

  onFilterChange() {
    this.currentPage.set(1);
    this.loadLogs();
  }

  onDateChange() {
    if (this.startDate) {
      this.filter.startDate = new Date(this.startDate);
    } else {
      delete this.filter.startDate;
    }
    this.onFilterChange();
  }

  hasActiveFilters(): boolean {
    return !!(this.filter.action || this.filter.entityType || this.filter.status || this.filter.startDate);
  }

  clearFilters() {
    this.filter = {};
    this.startDate = '';
    this.currentPage.set(1);
    this.loadLogs();
  }

  previousPage() {
    if (this.currentPage() > 1) {
      this.currentPage.update(p => p - 1);
      this.loadLogs();
    }
  }

  nextPage() {
    const resp = this.response();
    if (resp && this.currentPage() < resp.totalPages) {
      this.currentPage.update(p => p + 1);
      this.loadLogs();
    }
  }

  viewLogDetails(log: AuditLog) {
    this.selectedLog.set(log);
  }

  closeLogDetails() {
    this.selectedLog.set(null);
  }
}