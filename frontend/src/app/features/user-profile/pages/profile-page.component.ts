import { Component, inject, signal, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router } from '@angular/router';
import { UserProfileService } from '../user-profile.service';
import { UserProfile } from '../models/user-profile.model';
import { ProfileViewComponent } from '../components/profile-view.component';

@Component({
  selector: 'app-profile-page',
  standalone: true,
  imports: [CommonModule, ProfileViewComponent],
  template: `
    <div class="min-h-screen bg-gray-50">
      <div class="container mx-auto px-4 py-8 max-w-4xl">
        <!-- Header -->
        <div class="mb-8">
          <h1 class="text-3xl font-bold text-gray-900">My Profile</h1>
          <p class="text-gray-600 mt-2">View and manage your profile information</p>
        </div>

        <!-- Loading State -->
        @if (loading()) {
          <div class="bg-white rounded-lg shadow-sm p-8">
            <div class="flex items-center justify-center">
              <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
              <span class="ml-3 text-gray-600">Loading profile...</span>
            </div>
          </div>
        }

        <!-- Error State -->
        @if (error()) {
          <div class="bg-red-50 border border-red-200 rounded-lg p-6">
            <div class="flex items-start">
              <svg class="w-6 h-6 text-red-600 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path>
              </svg>
              <div class="ml-3 flex-1">
                <h3 class="text-red-800 font-medium">Error Loading Profile</h3>
                <p class="text-red-700 mt-1">{{ error() }}</p>
                <button
                  (click)="loadProfile()"
                  class="mt-3 px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors"
                >
                  Try Again
                </button>
              </div>
            </div>
          </div>
        }

        <!-- Profile Content -->
        @if (!loading() && !error() && profile()) {
          <app-profile-view
            [profile]="profile()!"
            (edit)="navigateToEdit()"
          />
        }

        <!-- Empty State (No Profile) -->
        @if (!loading() && !error() && !profile()) {
          <div class="bg-white rounded-lg shadow-sm p-12 text-center">
            <svg class="w-16 h-16 text-gray-400 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"></path>
            </svg>
            <h3 class="text-xl font-semibold text-gray-900 mb-2">No Profile Found</h3>
            <p class="text-gray-600 mb-6">Create your profile to get started</p>
            <button
              (click)="navigateToEdit()"
              class="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
            >
              Create Profile
            </button>
          </div>
        }
      </div>
    </div>
  `,
  styles: [`
    :host {
      display: block;
    }
  `]
})
export class ProfilePageComponent implements OnInit {
  private userProfileService = inject(UserProfileService);
  private router = inject(Router);

  profile = signal<UserProfile | null>(null);
  loading = signal(false);
  error = signal<string | null>(null);

  async ngOnInit() {
    await this.loadProfile();
  }

  async loadProfile() {
    this.loading.set(true);
    this.error.set(null);

    try {
      // Fetch current user's profile from authenticated session
      const data = await this.userProfileService.getCurrentUserProfile();
      this.profile.set(data);
    } catch (err: any) {
      console.error('Error loading profile:', err);
      this.error.set(err.message || 'Failed to load profile. Please try again.');
    } finally {
      this.loading.set(false);
    }
  }

  navigateToEdit() {
    this.router.navigate(['/profile/edit']);
  }
}