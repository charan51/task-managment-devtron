import { Component, Input, Output, EventEmitter, signal, inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { UserProfileService } from '../user-profile.service';

@Component({
  selector: 'app-avatar-upload',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="flex items-start space-x-6">
      <!-- Current Avatar Preview -->
      <div class="flex-shrink-0">
        @if (previewUrl() || currentAvatar) {
          <img
            [src]="previewUrl() || currentAvatar"
            alt="Profile avatar"
            class="w-32 h-32 rounded-full object-cover border-4 border-gray-200"
          />
        } @else {
          <div class="w-32 h-32 rounded-full bg-gray-200 flex items-center justify-center border-4 border-gray-300">
            <svg class="w-16 h-16 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"></path>
            </svg>
          </div>
        }
      </div>

      <!-- Upload Controls -->
      <div class="flex-1">
        <div class="mb-4">
          <h3 class="text-sm font-medium text-gray-900 mb-1">Upload New Picture</h3>
          <p class="text-sm text-gray-600">JPG, PNG or GIF. Max size 5MB.</p>
        </div>

        <!-- File Input -->
        <div class="space-y-3">
          <input
            #fileInput
            type="file"
            accept="image/jpeg,image/png,image/gif"
            (change)="onFileSelected($event)"
            class="hidden"
          />

          <div class="flex items-center space-x-3">
            <button
              type="button"
              (click)="fileInput.click()"
              [disabled]="uploading()"
              class="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              Choose File
            </button>

            @if (selectedFile()) {
              <span class="text-sm text-gray-600">{{ selectedFile()?.name }}</span>
            }
          </div>

          @if (selectedFile() && !uploading()) {
            <button
              type="button"
              (click)="uploadFile()"
              class="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors"
            >
              Upload Picture
            </button>
          }
        </div>

        <!-- Upload Progress -->
        @if (uploading()) {
          <div class="mt-4">
            <div class="flex items-center justify-between mb-2">
              <span class="text-sm text-gray-600">Uploading...</span>
              <span class="text-sm font-medium text-blue-600">{{ uploadProgress() }}%</span>
            </div>
            <div class="w-full bg-gray-200 rounded-full h-2">
              <div
                class="bg-blue-600 h-2 rounded-full transition-all duration-300"
                [style.width.%]="uploadProgress()"
              ></div>
            </div>
          </div>
        }

        <!-- Error Message -->
        @if (error()) {
          <div class="mt-4 p-3 bg-red-50 border border-red-200 rounded-lg">
            <div class="flex items-start">
              <svg class="w-5 h-5 text-red-600 mt-0.5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path>
              </svg>
              <p class="text-sm text-red-700">{{ error() }}</p>
            </div>
          </div>
        }

        <!-- Success Message -->
        @if (success()) {
          <div class="mt-4 p-3 bg-green-50 border border-green-200 rounded-lg">
            <div class="flex items-start">
              <svg class="w-5 h-5 text-green-600 mt-0.5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path>
              </svg>
              <p class="text-sm text-green-700">Avatar uploaded successfully!</p>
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
export class AvatarUploadComponent {
  @Input() currentAvatar?: string;
  @Output() avatarUploaded = new EventEmitter<string>();

  private userProfileService = inject(UserProfileService);

  selectedFile = signal<File | null>(null);
  previewUrl = signal<string | null>(null);
  uploading = signal(false);
  uploadProgress = signal(0);
  error = signal<string | null>(null);
  success = signal(false);

  private readonly MAX_FILE_SIZE = 5 * 1024 * 1024; // 5MB
  private readonly ALLOWED_TYPES = ['image/jpeg', 'image/png', 'image/gif'];

  onFileSelected(event: Event) {
    const input = event.target as HTMLInputElement;
    const file = input.files?.[0];

    this.error.set(null);
    this.success.set(false);

    if (!file) {
      return;
    }

    // Validate file type
    if (!this.ALLOWED_TYPES.includes(file.type)) {
      this.error.set('Invalid file type. Please upload JPG, PNG, or GIF.');
      return;
    }

    // Validate file size
    if (file.size > this.MAX_FILE_SIZE) {
      this.error.set('File size exceeds 5MB. Please choose a smaller file.');
      return;
    }

    this.selectedFile.set(file);

    // Create preview
    const reader = new FileReader();
    reader.onload = (e) => {
      this.previewUrl.set(e.target?.result as string);
    };
    reader.readAsDataURL(file);
  }

  async uploadFile() {
    const file = this.selectedFile();
    if (!file) return;

    this.uploading.set(true);
    this.error.set(null);
    this.success.set(false);
    this.uploadProgress.set(0);

    try {
      // Simulate upload progress
      const progressInterval = setInterval(() => {
        const current = this.uploadProgress();
        if (current < 90) {
          this.uploadProgress.set(current + 10);
        }
      }, 200);

      const response = await this.userProfileService.uploadAvatar(file);
      
      clearInterval(progressInterval);
      this.uploadProgress.set(100);

      // Emit the uploaded avatar URL
      this.avatarUploaded.emit(response.url);
      this.success.set(true);

      // Reset after success
      setTimeout(() => {
        this.selectedFile.set(null);
        this.success.set(false);
        this.uploadProgress.set(0);
      }, 2000);
    } catch (err: any) {
      console.error('Upload error:', err);
      this.error.set(err.message || 'Failed to upload avatar. Please try again.');
    } finally {
      this.uploading.set(false);
    }
  }
}