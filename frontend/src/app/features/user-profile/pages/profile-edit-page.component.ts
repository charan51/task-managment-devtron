import { Component, inject, signal, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router } from '@angular/router';
import { UserProfileService } from '../user-profile.service';
import { UserProfile } from '../models/user-profile.model';
import { ProfileEditFormComponent } from '../components/profile-edit-form.component';
import { AvatarUploadComponent } from '../components/avatar-upload.component';
import { PreferencesFormComponent } from '../components/preferences-form.component';

@Component({
  selector: 'app-profile-edit-page',
  standalone: true,
  imports: [
    CommonModule,
    ProfileEditFormComponent,
    AvatarUploadComponent,
    PreferencesFormComponent
  ],
  template: `
    <div class="min-h-screen bg-gray-50">
      <div class="container mx-auto px-4 py-8 max-w-4xl">
        <!-- Header -->
        <div class="mb-8 flex items-center justify-between">
          <div>
            <h1 class="text-3xl font-bold text-gray-900">Edit Profile</h1>
            <p class="text-gray-600 mt-2">Update your profile information and preferences</p>
          </div>
          <button
            (click)="navigateBack()"
            class="px-4 py-2 text-gray-700 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors"
          >
            Cancel
          </button>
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
          <div class="bg-red-50 border border-red-200 rounded-lg p-6 mb-6">
            <div class="flex items-start">
              <svg class="w-6 h-6 text-red-600 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path>
              </svg>
              <div class="ml-3 flex-1">
                <h3 class="text-red-800 font-medium">Error</h3>
                <p class="text-red-700 mt-1">{{ error() }}</p>
              </div>
              <button
                (click)="error.set(null)"
                class="text-red-600 hover:text-red-800"
              >
                <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
                </svg>
              </button>
            </div>
          </div>
        }

        <!-- Success Message -->
        @if (successMessage()) {
          <div class="bg-green-50 border border-green-200 rounded-lg p-6 mb-6">
            <div class="flex items-start">
              <svg class="w-6 h-6 text-green-600 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path>
              </svg>
              <div class="ml-3 flex-1">
                <h3 class="text-green-800 font-medium">Success</h3>
                <p class="text-green-700 mt-1">{{ successMessage() }}</p>
              </div>
              <button
                (click)="successMessage.set(null)"
                class="text-green-600 hover:text-green-800"
              >
                <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
                </svg>
              </button>
            </div>
          </div>
        }

        <!-- Edit Forms -->
        @if (!loading() && profile()) {
          <div class="space-y-6">
            <!-- Avatar Upload Section -->
            <div class="bg-white rounded-lg shadow-sm p-6">
              <h2 class="text-xl font-semibold text-gray-900 mb-4">Profile Picture</h2>
              <app-avatar-upload
                [currentAvatar]="profile()!.avatar"
                (avatarUploaded)="handleAvatarUpload($event)"
              />
            </div>

            <!-- Basic Info Section -->
            <div class="bg-white rounded-lg shadow-sm p-6">
              <h2 class="text-xl font-semibold text-gray-900 mb-4">Basic Information</h2>
              <app-profile-edit-form
                [profile]="profile()!"
                [saving]="saving()"
                (save)="handleProfileSave($event)"
              />
            </div>

            <!-- Preferences Section -->
            <div class="bg-white rounded-lg shadow-sm p-6">
              <h2 class="text-xl font-semibold text-gray-900 mb-4">Preferences & Privacy</h2>
              <app-preferences-form
                [preferences]="profile()!.preferences"
                [saving]="saving()"
                (save)="handlePreferencesSave($event)"
              />
            </div>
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
export class ProfileEditPageComponent implements OnInit {
  private userProfileService = inject(UserProfileService);
  private router = inject(Router);

  profile = signal<UserProfile | null>(null);
  loading = signal(false);
  saving = signal(false);
  error = signal<string | null>(null);
  successMessage = signal<string | null>(null);

  async ngOnInit() {
    await this.loadProfile();
  }

  async loadProfile() {
    this.loading.set(true);
    this.error.set(null);

    try {
      const data = await this.userProfileService.getCurrentUserProfile();
      this.profile.set(data);
    } catch (err: any) {
      console.error('Error loading profile:', err);
      this.error.set(err.message || 'Failed to load profile. Please try again.');
    } finally {
      this.loading.set(false);
    }
  }

  async handleAvatarUpload(avatarUrl: string) {
    if (!this.profile()) return;

    this.saving.set(true);
    this.error.set(null);

    try {
      const updated = await this.userProfileService.update(
        this.profile()!.id,
        { avatar: avatarUrl }
      );
      this.profile.set(updated);
      this.successMessage.set('Profile picture updated successfully!');
      setTimeout(() => this.successMessage.set(null), 3000);
    } catch (err: any) {
      console.error('Error updating avatar:', err);
      this.error.set(err.message || 'Failed to update profile picture.');
    } finally {
      this.saving.set(false);
    }
  }

  async handleProfileSave(data: { name: string; email: string }) {
    if (!this.profile()) return;

    this.saving.set(true);
    this.error.set(null);

    try {
      const updated = await this.userProfileService.update(
        this.profile()!.id,
        data
      );
      this.profile.set(updated);
      this.successMessage.set('Profile information updated successfully!');
      setTimeout(() => this.successMessage.set(null), 3000);
    } catch (err: any) {
      console.error('Error updating profile:', err);
      this.error.set(err.message || 'Failed to update profile information.');
    } finally {
      this.saving.set(false);
    }
  }

  async handlePreferencesSave(preferences: any) {
    if (!this.profile()) return;

    this.saving.set(true);
    this.error.set(null);

    try {
      const updated = await this.userProfileService.update(
        this.profile()!.id,
        { preferences }
      );
      this.profile.set(updated);
      this.successMessage.set('Preferences updated successfully!');
      setTimeout(() => this.successMessage.set(null), 3000);
    } catch (err: any) {
      console.error('Error updating preferences:', err);
      this.error.set(err.message || 'Failed to update preferences.');
    } finally {
      this.saving.set(false);
    }
  }

  navigateBack() {
    this.router.navigate(['/profile']);
  }
}