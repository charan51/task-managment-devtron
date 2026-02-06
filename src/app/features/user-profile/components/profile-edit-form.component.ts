import { Component, Input, Output, EventEmitter, signal, inject, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormBuilder, FormGroup, ReactiveFormsModule, Validators } from '@angular/forms';
import { UserProfile } from '../models/user-profile.model';
import { UserProfileService } from '../user-profile.service';

@Component({
  selector: 'app-profile-edit-form',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule],
  template: `
    <form [formGroup]="form" (ngSubmit)="onSubmit()" class="space-y-6">
      <!-- Name Field -->
      <div>
        <label for="name" class="block text-sm font-medium text-gray-700 mb-2">
          Full Name *
        </label>
        <input
          id="name"
          type="text"
          formControlName="name"
          class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          [class.border-red-500]="form.get('name')?.invalid && form.get('name')?.touched"
          placeholder="Enter your full name"
        />
        @if (form.get('name')?.invalid && form.get('name')?.touched) {
          <div class="mt-1 text-sm text-red-600">
            @if (form.get('name')?.errors?.['required']) {
              <p>Name is required</p>
            }
            @if (form.get('name')?.errors?.['minlength']) {
              <p>Name must be at least 2 characters</p>
            }
          </div>
        }
      </div>

      <!-- Email Field -->
      <div>
        <label for="email" class="block text-sm font-medium text-gray-700 mb-2">
          Email Address *
        </label>
        <input
          id="email"
          type="email"
          formControlName="email"
          (blur)="validateEmailAsync()"
          class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          [class.border-red-500]="form.get('email')?.invalid && form.get('email')?.touched"
          placeholder="your.email@example.com"
        />
        @if (validatingEmail()) {
          <div class="mt-1 text-sm text-gray-600 flex items-center">
            <div class="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-600 mr-2"></div>
            Validating email...
          </div>
        }
        @if (form.get('email')?.invalid && form.get('email')?.touched) {
          <div class="mt-1 text-sm text-red-600">
            @if (form.get('email')?.errors?.['required']) {
              <p>Email is required</p>
            }
            @if (form.get('email')?.errors?.['email']) {
              <p>Please enter a valid email address</p>
            }
            @if (form.get('email')?.errors?.['pattern']) {
              <p>Email format is invalid</p>
            }
            @if (form.get('email')?.errors?.['serverValidation']) {
              <p>{{ form.get('email')?.errors?.['serverValidation'] }}</p>
            }
          </div>
        }
        @if (form.get('email')?.valid && form.get('email')?.touched && !validatingEmail()) {
          <div class="mt-1 text-sm text-green-600 flex items-center">
            <svg class="w-4 h-4 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"></path>
            </svg>
            Email is valid
          </div>
        }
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
          [disabled]="form.invalid || saving || validatingEmail()"
          class="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center"
        >
          @if (saving) {
            <div class="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
          }
          {{ saving ? 'Saving...' : 'Save Changes' }}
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
export class ProfileEditFormComponent implements OnInit {
  @Input({ required: true }) profile!: UserProfile;
  @Input() saving = false;
  @Output() save = new EventEmitter<{ name: string; email: string }>();

  private fb = inject(FormBuilder);
  private userProfileService = inject(UserProfileService);

  form!: FormGroup;
  validatingEmail = signal(false);
  private originalEmail = '';

  ngOnInit() {
    this.originalEmail = this.profile.email;
    this.form = this.fb.group({
      name: [
        this.profile.name,
        [Validators.required, Validators.minLength(2)]
      ],
      email: [
        this.profile.email,
        [
          Validators.required,
          Validators.email,
          Validators.pattern(/^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/)
        ]
      ]
    });
  }

  async validateEmailAsync() {
    const emailControl = this.form.get('email');
    if (!emailControl || emailControl.invalid || emailControl.value === this.originalEmail) {
      return;
    }

    this.validatingEmail.set(true);

    try {
      const result = await this.userProfileService.validateEmail(emailControl.value);
      if (!result.valid) {
        emailControl.setErrors({
          serverValidation: result.message || 'Email is not available'
        });
      }
    } catch (err: any) {
      console.error('Email validation error:', err);
      emailControl.setErrors({
        serverValidation: 'Unable to validate email. Please try again.'
      });
    } finally {
      this.validatingEmail.set(false);
    }
  }

  onSubmit() {
    if (this.form.valid && !this.saving) {
      this.save.emit(this.form.value);
    }
  }

  resetForm() {
    this.form.patchValue({
      name: this.profile.name,
      email: this.profile.email
    });
    this.form.markAsPristine();
    this.form.markAsUntouched();
  }
}