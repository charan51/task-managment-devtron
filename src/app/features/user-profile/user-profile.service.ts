import { Injectable, inject } from '@angular/core';
import { ApiService } from '@core/services/api.service';
import {
  UserProfile,
  UpdateUserProfileDto,
  CreateUserProfileDto,
  AvatarUploadResponse
} from './models/user-profile.model';

@Injectable({ providedIn: 'root' })
export class UserProfileService {
  private api = inject(ApiService);
  private basePath = '/api/userprofile';

  /**
   * Get all user profiles
   */
  getAll() {
    return this.api.get<UserProfile[]>(this.basePath);
  }

  /**
   * Get user profile by ID
   */
  getById(id: string) {
    return this.api.get<UserProfile>(`${this.basePath}/${id}`);
  }

  /**
   * Get current authenticated user's profile
   */
  getCurrentUserProfile() {
    return this.api.get<UserProfile>(`${this.basePath}/me`);
  }

  /**
   * Create new user profile
   */
  create(data: CreateUserProfileDto) {
    return this.api.post<UserProfile>(this.basePath, data);
  }

  /**
   * Update user profile by ID
   */
  update(id: string, data: UpdateUserProfileDto) {
    return this.api.put<UserProfile>(`${this.basePath}/${id}`, data);
  }

  /**
   * Delete user profile by ID
   */
  delete(id: string) {
    return this.api.delete<void>(`${this.basePath}/${id}`);
  }

  /**
   * Upload avatar image
   */
  uploadAvatar(file: File) {
    const formData = new FormData();
    formData.append('avatar', file);
    return this.api.post<AvatarUploadResponse>(`${this.basePath}/avatar`, formData);
  }

  /**
   * Validate email format and availability
   */
  validateEmail(email: string) {
    return this.api.post<{ valid: boolean; message?: string }>(
      `${this.basePath}/validate-email`,
      { email }
    );
  }
}