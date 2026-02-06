import { Component, Input, Output, EventEmitter, signal, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormBuilder, FormGroup, ReactiveFormsModule } from '@angular/forms';
import { UserPreferences } from '../models/user-profile.model';

@Component({
  selector: 'app-preferences-form',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
  template: `
    <form [formGroup]="form" (ngSubmit)="onSubmit()" class="space-y-6">
      <!-- Profile Visibility -->
      <div>
        <label class="block text-sm font-medium text-gray-700 mb-3">
          Profile Visibility
        </label>
        <div class="space-y-2">
          <label class="flex items-center p-3 border border-gray-300 rounded-lg cursor-pointer hover:bg-gray-50 transition-colors"
                 [class.border-blue-500]="form.get('profileVisibility')?.value === 'public'"
                 [class.bg-blue-50]="form.get('profileVisibility')?.value === 'public'">
            <input
              type="radio"
              formControlName="profileVisibility"
              value="public"
              class="w-4 h-4 text-blue-600 focus:ring-blue-500"
            />
            <div class="ml-3">
              <span class="font-medium text-gray-900">Public</span>
              <p class="text-sm text-gray-600">Anyone can view your profile</p>
            </div>
          </label>

          <label class="flex items-center p-3 border border-gray-300 rounded-lg cursor-pointer hover:bg-gray-50 transition-colors"
                 [class.border-blue-500]="form.get('profileVisibility')?.value === 'connections'"
                 [class.bg-blue-50]="form.get('profileVisibility')?.value === 'connections'">
            <input
              type="radio"
              formControlName="profileVisibility"
              value="connections"
              class="w-4 h-4 text-blue-600 focus:ring-blue-500"
            />
            <div class="ml-3">
              <span class="font-medium text-gray-900">Connections Only</span>
              <p class="text-sm text-gray-600">Only your connections can view your profile</p>
            </div>
          </label>

          <label class="flex items-center p-3 border border-gray-300 rounded-lg cursor-pointer hover:bg-gray-50 transition-colors"
                 [class.border-blue-500]="form.get('profileVisibility')?.value === 'private'"
                 [class.bg-blue-50]="form.get('profileVisibility')?.value === 'private'">
            <input
              type="radio"
              formControlName="profileVisibility"
              value="private"
              class="w-4 h-4 text-blue-600 focus:ring-blue-500"
            />
            <div class="ml-3">
              <span class="font-medium text-gray-900">Private</span>
              <p class="text-sm text-gray-600">Only you can view your profile</p>
            </div>
          </label>
        </div>
      </div>

      <!-- Visibility Toggles -->
      <div class="border-t border-gray-200 pt-6">
        <h3 class="text-sm font-medium text-gray-700 mb-4">Visibility Options</h3>
        <div class="space-y-4">
          <div class="flex items-center justify-between">
            <div>
              <label for="showEmail" class="font-medium text-gray-900">Show Email Address</label>
              <p class="text-sm text-gray-600">Display your email on your profile</p>
            </div>
            <button
              type="button"
              (click)="toggleControl('showEmail')"
              [class]="form.get('showEmail')?.value ? 'bg-blue-600' : 'bg-gray-200'"
              class="relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2"
            >
              <span
                [class]="form.get('showEmail')?.value ? 'translate-x-5' : 'translate-x-0'"
                class="pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out"
              ></span>
            </button>
          </div>

          <div class="flex items-center justify-between">
            <div>
              <label for="showAvatar" class="font-medium text-gray-900">Show Profile Picture</label>
              <p class="text-sm text-gray-600">Display your avatar on your profile</p>
            </div>
            <button
              type="button"
              (click)="toggleControl('showAvatar')"
              [class]="form.get('showAvatar')?.value ? 'bg-blue-600' : 'bg-gray-200'"
              class="relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2"
            >
              <span
                [class]="form.get('showAvatar')?.value ? 'translate-x-5' : 'translate-x-0'"
                class="pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out"
              ></span>
            </button>
          </div>
        </div>
      </div>

      <!-- Notification Preferences -->
      <div class="border-t border-gray-200 pt-6">
        <h3 class="text-sm font-medium text-gray-700 mb-4">Notifications</h3>
        <div class="space-y-4">
          <div class="flex items-center justify-between">
            <div>
              <label for="emailNotifications" class="font-medium text-gray-900">Email Notifications</label>
              <p class="text-sm text-gray-600">Receive updates via email</p>
            </div>
            <button
              type="button"
              (click)="toggleControl('emailNotifications')"
              [class]="form.get('emailNotifications')?.value ? 'bg-blue-600' : 'bg-gray-200'"
              class="relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2"
            >
              <span
                [class]="form.get('emailNotifications')?.value ? 'translate-x-5' : 'translate-x-0'"
                class="pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out"
              ></span>
            </button>
          </div>

          <div class="flex items-center justify-between">
            <div>
              <label for="pushNotifications" class="font-medium text-gray-900">Push Notifications</label>
              <p class="text-sm text-gray-600">Receive push notifications in browser</p>
            </div>
            <button
              type="button"
              (click)="toggleControl('pushNotifications')"
              [class]="form.get('pushNotifications')?.value ? 'bg-blue-600' : 'bg-gray-200'"
              class="relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2"
            >
              <span
                [class]="form.get('pushNotifications')?.value ? 'translate-x-5' : 'translate-x-0'"
                class="pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out"
              ></span>
            </button>
          </div>
        </div>
      </div>

      <!-- Theme Selection -->
      <div class="border-t border-gray-200 pt-6">
        <label class="block text-sm font-medium text-gray-700 mb-3">
          Theme Preference
        </label>
        <div class="grid grid-cols-3 gap-3">
          <label class="flex flex-col items-center p-4 border border-gray-300 rounded-lg cursor-pointer hover:bg-gray-50 transition-colors"
                 [class.border-blue-500]="form.get('theme')?.value === 'light'"
                 [class.bg-blue-50]="form.get('theme')?.value === 'light'">
            <input
              type="radio"
              formControlName="theme"
              value="light"
              class="sr-only"
            />
            <svg class="w-8 h-8 text-gray-700 mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364 6.364l-.707-.707M6.343 6.343l-.707-.707m12.728 0l-.707.707M6.343 17.657l-.707.707M16 12a4 4 0 11-8 0 4 4 0 018 0z"></path>
            </svg>
            <span class="text-sm font-medium text-gray-900">Light</span>
          </label>

          <label class="flex flex-col items-center p-4 border border-gray-300 rounded-lg cursor-pointer hover:bg-gray-50 transition-colors"
                 [class.border-blue-500]="form.get('theme')?.value === 'dark'"
                 [class.bg-blue-50]="form.get('theme')?.value === 'dark'">
            <input
              type="radio"
              formControlName="theme"
              value="dark"
              class="sr-only"
            />
            <svg class="w-8 h-8 text-gray-700 mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z"></path>
            </svg>
            <span class="text-sm font-medium text-gray-900">Dark</span>
          </label>

          <label class="flex flex-col items-center p-4 border border-gray-300 rounded-lg cursor-pointer hover:bg-gray-50 transition-colors"
                 [class.border-blue-500]="form.get('theme')?.value === 'auto'"
                 [class.bg-blue-50]="form.get('theme')?.value === 'auto'">
            <input
              type="radio"
              formControlName="theme"
              value="auto"
              class="sr-only"
            />
            <svg class="w-8 h-8 text-gray-700 mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z"></path>
            </svg>
            <span class="text-sm font-medium text-gray-900">Auto</span>
          </label>
        </div>
      </div>

      <!-- Form Actions -->
      <div class="flex items-center justify-end space-x-3 pt-4 border-t border-gray-200">
        <button
          type="button"
          (click)="resetForm()"
          [disabled]="saving"
          class="px-6 py-2 text-gray-700 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
        >
          Reset
        </button>
        <button
          type="submit"
          [disabled]="form.invalid || saving || !form.dirty"
          class="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center"
        >
          @if (saving) {
            <div class="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
          }
          {{ saving ? 'Saving...' : 'Save Preferences' }}
        </button>
      </div>
    </form>
  `,
  styles: [`
    :host {
      display: block;
    }
  `]
})
export class PreferencesFormComponent implements OnInit {
  @Input({ required: true }) preferences!: UserPreferences;
  @Input() saving = false;
  @Output() save = new EventEmitter<UserPreferences>();

  private fb = inject(FormBuilder);
  form!: FormGroup;

  ngOnInit() {
    this.form = this.fb.group({
      profileVisibility: [this.preferences.profileVisibility],
      showEmail: [this.preferences.showEmail],
      showAvatar: [this.preferences.showAvatar],
      emailNotifications: [this.preferences.emailNotifications],
      pushNotifications: [this.preferences.pushNotifications],
      theme: [this.preferences.theme]
    });
  }

  toggleControl(controlName: string) {
    const control = this.form.get(controlName);
    if (control) {
      control.setValue(!control.value);
      this.form.markAsDirty();
    }
  }

  onSubmit() {
    if (this.form.valid && !this.saving) {
      this.save.emit(this.form.value);
    }
  }

  resetForm() {
    this.form.patchValue(this.preferences);
    this.form.markAsPristine();
    this.form.markAsUntouched();
  }
}