import { Component, inject, signal, computed, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { AdminDashboardService } from '../admin-dashboard.service';
import { User, UserRole, UpdateUserRoleRequest } from '../models/admin-dashboard.model';

@Component({
  selector: 'app-user-management-page',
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
                  <h1 class="text-3xl font-bold text-gray-900">User Management</h1>
                  <p class="mt-1 text-sm text-gray-500">Manage users and assign roles</p>
                </div>
              </div>
            </div>
            <button
              (click)="loadUsers()"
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
        <!-- Search and Filter -->
        <div class="bg-white rounded-lg shadow p-4 mb-6">
          <div class="flex flex-col md:flex-row gap-4">
            <div class="flex-1">
              <input
                type="text"
                [(ngModel)]="searchTerm"
                (ngModelChange)="onSearchChange()"
                placeholder="Search by name or email..."
                class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>
            <select
              [(ngModel)]="filterRole"
              (ngModelChange)="onFilterChange()"
              class="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="">All Roles</option>
              <option value="Admin">Admin</option>
              <option value="Manager">Manager</option>
              <option value="User">User</option>
            </select>
            <select
              [(ngModel)]="filterStatus"
              (ngModelChange)="onFilterChange()"
              class="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="">All Status</option>
              <option value="active">Active</option>
              <option value="inactive">Inactive</option>
              <option value="suspended">Suspended</option>
            </select>
          </div>
        </div>

        <!-- Loading State -->
        @if (loading() && !users().length) {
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
                <h3 class="text-sm font-medium text-red-800">Error loading users</h3>
                <p class="mt-1 text-sm text-red-700">{{ error() }}</p>
              </div>
            </div>
          </div>
        }

        <!-- Success Message -->
        @if (successMessage()) {
          <div class="bg-green-50 border border-green-200 rounded-lg p-4 mb-6">
            <div class="flex items-start">
              <svg class="w-5 h-5 text-green-600 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
              </svg>
              <div class="ml-3">
                <p class="text-sm text-green-700">{{ successMessage() }}</p>
              </div>
            </div>
          </div>
        }

        <!-- Empty State -->
        @if (!loading() && filteredUsers().length === 0) {
          <div class="bg-white rounded-lg shadow p-12 text-center">
            <svg class="mx-auto h-12 w-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z" />
            </svg>
            <h3 class="mt-4 text-lg font-medium text-gray-900">No users found</h3>
            <p class="mt-2 text-sm text-gray-500">Try adjusting your search or filter criteria.</p>
          </div>
        }

        <!-- Users Table -->
        @if (filteredUsers().length > 0) {
          <div class="bg-white rounded-lg shadow overflow-hidden">
            <table class="min-w-full divide-y divide-gray-200">
              <thead class="bg-gray-50">
                <tr>
                  <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">User</th>
                  <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Role</th>
                  <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Status</th>
                  <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Last Login</th>
                  <th class="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">Actions</th>
                </tr>
              </thead>
              <tbody class="bg-white divide-y divide-gray-200">
                @for (user of filteredUsers(); track user.id) {
                  <tr class="hover:bg-gray-50">
                    <td class="px-6 py-4 whitespace-nowrap">
                      <div class="flex items-center">
                        <div class="flex-shrink-0 h-10 w-10 bg-blue-100 rounded-full flex items-center justify-center">
                          <span class="text-blue-600 font-semibold">{{ getInitials(user) }}</span>
                        </div>
                        <div class="ml-4">
                          <div class="text-sm font-medium text-gray-900">{{ user.firstName }} {{ user.lastName }}</div>
                          <div class="text-sm text-gray-500">{{ user.email }}</div>
                        </div>
                      </div>
                    </td>
                    <td class="px-6 py-4 whitespace-nowrap">
                      <span class="px-2 py-1 inline-flex text-xs leading-5 font-semibold rounded-full" [ngClass]="{
                        'bg-purple-100 text-purple-800': user.role === 'Admin',
                        'bg-blue-100 text-blue-800': user.role === 'Manager',
                        'bg-gray-100 text-gray-800': user.role === 'User'
                      }">
                        {{ user.role }}
                      </span>
                    </td>
                    <td class="px-6 py-4 whitespace-nowrap">
                      <span class="px-2 py-1 inline-flex text-xs leading-5 font-semibold rounded-full" [ngClass]="{
                        'bg-green-100 text-green-800': user.status === 'active',
                        'bg-gray-100 text-gray-800': user.status === 'inactive',
                        'bg-red-100 text-red-800': user.status === 'suspended'
                      }">
                        {{ user.status | titlecase }}
                      </span>
                    </td>
                    <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {{ user.lastLogin ? (user.lastLogin | date:'short') : 'Never' }}
                    </td>
                    <td class="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                      <button
                        (click)="openRoleModal(user)"
                        class="text-blue-600 hover:text-blue-900 mr-4"
                      >
                        Change Role
                      </button>
                      <button
                        (click)="viewAuditLogs(user)"
                        class="text-gray-600 hover:text-gray-900"
                      >
                        View Logs
                      </button>
                    </td>
                  </tr>
                }
              </tbody>
            </table>
          </div>
        }
      </div>
    </div>

    <!-- Role Assignment Modal -->
    @if (showRoleModal()) {
      <div class="fixed inset-0 bg-gray-500 bg-opacity-75 flex items-center justify-center z-50">
        <div class="bg-white rounded-lg shadow-xl max-w-md w-full mx-4">
          <div class="px-6 py-4 border-b border-gray-200">
            <h3 class="text-lg font-semibold text-gray-900">Change User Role</h3>
          </div>
          <div class="px-6 py-4">
            @if (selectedUser()) {
              <div class="mb-4">
                <p class="text-sm text-gray-600">User</p>
                <p class="text-base font-medium text-gray-900">{{ selectedUser()!.firstName }} {{ selectedUser()!.lastName }}</p>
                <p class="text-sm text-gray-500">{{ selectedUser()!.email }}</p>
              </div>
              <div class="mb-4">
                <p class="text-sm text-gray-600 mb-2">Current Role</p>
                <span class="px-2 py-1 inline-flex text-xs leading-5 font-semibold rounded-full" [ngClass]="{
                  'bg-purple-100 text-purple-800': selectedUser()!.role === 'Admin',
                  'bg-blue-100 text-blue-800': selectedUser()!.role === 'Manager',
                  'bg-gray-100 text-gray-800': selectedUser()!.role === 'User'
                }">
                  {{ selectedUser()!.role }}
                </span>
              </div>
              <div class="mb-4">
                <label class="block text-sm font-medium text-gray-700 mb-2">New Role</label>
                <select
                  [(ngModel)]="newRole"
                  class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                >
                  <option value="Admin">Admin</option>
                  <option value="Manager">Manager</option>
                  <option value="User">User</option>
                </select>
              </div>
              <div class="mb-4">
                <label class="block text-sm font-medium text-gray-700 mb-2">Reason (Optional)</label>
                <textarea
                  [(ngModel)]="roleChangeReason"
                  rows="3"
                  placeholder="Enter reason for role change..."
                  class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                ></textarea>
              </div>
              @if (roleChangeError()) {
                <div class="mb-4 bg-red-50 border border-red-200 rounded-lg p-3">
                  <p class="text-sm text-red-700">{{ roleChangeError() }}</p>
                </div>
              }
            }
          </div>
          <div class="px-6 py-4 bg-gray-50 flex justify-end gap-3 rounded-b-lg">
            <button
              (click)="closeRoleModal()"
              [disabled]="updatingRole()"
              class="px-4 py-2 border border-gray-300 rounded-lg text-gray-700 hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              Cancel
            </button>
            <button
              (click)="updateRole()"
              [disabled]="updatingRole() || !newRole || newRole === selectedUser()?.role"
              class="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              @if (updatingRole()) {
                <span class="flex items-center gap-2">
                  <svg class="animate-spin h-4 w-4" fill="none" viewBox="0 0 24 24">
                    <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                    <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                  </svg>
                  Updating...
                </span>
              } @else {
                Update Role
              }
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
export class UserManagementPageComponent implements OnInit {
  private service = inject(AdminDashboardService);

  users = signal<User[]>([]);
  loading = signal(false);
  error = signal<string | null>(null);
  successMessage = signal<string | null>(null);

  searchTerm = '';
  filterRole = '';
  filterStatus = '';

  showRoleModal = signal(false);
  selectedUser = signal<User | null>(null);
  newRole = '';
  roleChangeReason = '';
  updatingRole = signal(false);
  roleChangeError = signal<string | null>(null);

  filteredUsers = computed(() => {
    let filtered = this.users();

    if (this.searchTerm) {
      const term = this.searchTerm.toLowerCase();
      filtered = filtered.filter(u => 
        u.firstName.toLowerCase().includes(term) ||
        u.lastName.toLowerCase().includes(term) ||
        u.email.toLowerCase().includes(term)
      );
    }

    if (this.filterRole) {
      filtered = filtered.filter(u => u.role === this.filterRole);
    }

    if (this.filterStatus) {
      filtered = filtered.filter(u => u.status === this.filterStatus);
    }

    return filtered;
  });

  async ngOnInit() {
    await this.loadUsers();
  }

  async loadUsers() {
    this.loading.set(true);
    this.error.set(null);
    try {
      const data = await this.service.getAllUsers();
      this.users.set(data);
    } catch (err: any) {
      this.error.set(err.message || 'Failed to load users');
    } finally {
      this.loading.set(false);
    }
  }

  onSearchChange() {
    // Trigger computed signal update
  }

  onFilterChange() {
    // Trigger computed signal update
  }

  getInitials(user: User): string {
    return `${user.firstName.charAt(0)}${user.lastName.charAt(0)}`.toUpperCase();
  }

  openRoleModal(user: User) {
    this.selectedUser.set(user);
    this.newRole = user.role;
    this.roleChangeReason = '';
    this.roleChangeError.set(null);
    this.showRoleModal.set(true);
  }

  closeRoleModal() {
    this.showRoleModal.set(false);
    this.selectedUser.set(null);
    this.newRole = '';
    this.roleChangeReason = '';
    this.roleChangeError.set(null);
  }

  async updateRole() {
    const user = this.selectedUser();
    if (!user || !this.newRole) return;

    this.updatingRole.set(true);
    this.roleChangeError.set(null);

    try {
      const request: UpdateUserRoleRequest = {
        userId: user.id,
        newRole: this.newRole as UserRole,
        reason: this.roleChangeReason || undefined
      };

      const updatedUser = await this.service.updateUserRole(request);
      
      // Update user in list
      this.users.update(users => 
        users.map(u => u.id === updatedUser.id ? updatedUser : u)
      );

      this.successMessage.set(`Successfully updated ${user.firstName} ${user.lastName}'s role to ${this.newRole}`);
      setTimeout(() => this.successMessage.set(null), 5000);

      this.closeRoleModal();
    } catch (err: any) {
      this.roleChangeError.set(err.message || 'Failed to update user role');
    } finally {
      this.updatingRole.set(false);
    }
  }

  viewAuditLogs(user: User) {
    // Navigate to audit logs filtered by user
    window.location.href = `/admin-dashboard/audit-logs?userId=${user.id}`;
  }
}