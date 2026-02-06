import { Component, Input, Output, EventEmitter } from '@angular/core';
import { CommonModule } from '@angular/common';
import { UserProfile } from '../models/user-profile.model';

@Component({
  selector: 'app-profile-view',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="bg-white rounded-lg shadow-sm overflow-hidden">
      <!-- Profile Header -->
      <div class="bg-gradient-to-r from-blue-500 to-blue-600 px-6 py-8">
        <div class="flex items-center justify-between">
          <div class="flex items-center space-x-4">
            <!-- Avatar -->
            <div class="relative">
              @if (profile.avatar && profile.preferences.showAvatar) {
                <img
                  [src]="profile.avatar"
                  [alt]="profile.name"
                  class="w-24 h-24 rounded-full border-4 border-white object-cover"
                />
              } @else {
                <div class="w-24 h-24 rounded-full border-4 border-white bg-white flex items-center justify-center">
                  <span class="text-3xl font-bold text-blue-600">
                    {{ getInitials(profile.name) }}
                  </span>
                </div>
              }
              <div class="absolute bottom-0 right-0 w-6 h-6 bg-green-500 rounded-full border-2 border-white"></div>
            </div>

            <!-- Name and Email -->
            <div class="text-white">
              <h2 class="text-2xl font-bold">{{ profile.name }}</h2>
              @if (profile.preferences.showEmail) {
                <p class="text-blue-100 mt-1">{{ profile.email }}</p>
              }
              <div class="flex items-center mt-2 space-x-2">
                <span class="px-2 py-1 bg-blue-400 bg-opacity-50 rounded text-xs font-medium">
                  {{ getVisibilityLabel(profile.preferences.profileVisibility) }}
                </span>
              </div>
            </div>
          </div>

          <!-- Edit Button -->
          <button
            (click)="edit.emit()"
            class="px-6 py-3 bg-white text-blue-600 rounded-lg hover:bg-blue-50 transition-colors font-medium shadow-sm"
          >
            Edit Profile
          </button>
        </div>
      </div>

      <!-- Profile Details -->
      <div class="p-6">
        <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
          <!-- Account Information -->
          <div>
            <h3 class="text-lg font-semibold text-gray-900 mb-4">Account Information</h3>
            <div class="space-y-3">
              <div class="flex items-start">
                <svg class="w-5 h-5 text-gray-400 mt-0.5 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"></path>
                </svg>
                <div>
                  <p class="text-sm text-gray-500">Full Name</p>
                  <p class="text-gray-900 font-medium">{{ profile.name }}</p>
                </div>
              </div>

              <div class="flex items-start">
                <svg class="w-5 h-5 text-gray-400 mt-0.5 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"></path>
                </svg>
                <div>
                  <p class="text-sm text-gray-500">Email Address</p>
                  <p class="text-gray-900 font-medium">{{ profile.email }}</p>
                </div>
              </div>

              <div class="flex items-start">
                <svg class="w-5 h-5 text-gray-400 mt-0.5 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z"></path>
                </svg>
                <div>
                  <p class="text-sm text-gray-500">Member Since</p>
                  <p class="text-gray-900 font-medium">{{ formatDate(profile.createdAt) }}</p>
                </div>
              </div>
            </div>
          </div>

          <!-- Preferences -->
          <div>
            <h3 class="text-lg font-semibold text-gray-900 mb-4">Preferences</h3>
            <div class="space-y-3">
              <div class="flex items-center justify-between py-2">
                <span class="text-gray-700">Profile Visibility</span>
                <span class="px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm font-medium">
                  {{ getVisibilityLabel(profile.preferences.profileVisibility) }}
                </span>
              </div>

              <div class="flex items-center justify-between py-2">
                <span class="text-gray-700">Show Email</span>
                <span [class]="profile.preferences.showEmail ? 'text-green-600' : 'text-gray-400'">
                  {{ profile.preferences.showEmail ? 'Visible' : 'Hidden' }}
                </span>
              </div>

              <div class="flex items-center justify-between py-2">
                <span class="text-gray-700">Show Avatar</span>
                <span [class]="profile.preferences.showAvatar ? 'text-green-600' : 'text-gray-400'">
                  {{ profile.preferences.showAvatar ? 'Visible' : 'Hidden' }}
                </span>
              </div>

              <div class="flex items-center justify-between py-2">
                <span class="text-gray-700">Email Notifications</span>
                <span [class]="profile.preferences.emailNotifications ? 'text-green-600' : 'text-gray-400'">
                  {{ profile.preferences.emailNotifications ? 'Enabled' : 'Disabled' }}
                </span>
              </div>

              <div class="flex items-center justify-between py-2">
                <span class="text-gray-700">Push Notifications</span>
                <span [class]="profile.preferences.pushNotifications ? 'text-green-600' : 'text-gray-400'">
                  {{ profile.preferences.pushNotifications ? 'Enabled' : 'Disabled' }}
                </span>
              </div>

              <div class="flex items-center justify-between py-2">
                <span class="text-gray-700">Theme</span>
                <span class="px-3 py-1 bg-gray-100 text-gray-800 rounded-full text-sm font-medium capitalize">
                  {{ profile.preferences.theme }}
                </span>
              </div>
            </div>
          </div>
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
export class ProfileViewComponent {
  @Input({ required: true }) profile!: UserProfile;
  @Output() edit = new EventEmitter<void>();

  getInitials(name: string): string {
    return name
      .split(' ')
      .map(n => n[0])
      .join('')
      .toUpperCase()
      .slice(0, 2);
  }

  getVisibilityLabel(visibility: string): string {
    const labels: Record<string, string> = {
      public: 'Public',
      private: 'Private',
      connections: 'Connections Only'
    };
    return labels[visibility] || visibility;
  }

  formatDate(date: Date): string {
    return new Date(date).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    });
  }
}