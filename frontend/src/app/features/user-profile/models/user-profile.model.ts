export interface UserProfile {
  id: string;
  name: string;
  email: string;
  avatar?: string;
  preferences: UserPreferences;
  createdAt: Date;
  updatedAt: Date;
}

export interface UserPreferences {
  profileVisibility: 'public' | 'private' | 'connections';
  showEmail: boolean;
  showAvatar: boolean;
  emailNotifications: boolean;
  pushNotifications: boolean;
  theme: 'light' | 'dark' | 'auto';
}

export interface UpdateUserProfileDto {
  name?: string;
  email?: string;
  avatar?: string;
  preferences?: Partial<UserPreferences>;
}

export interface CreateUserProfileDto {
  name: string;
  email: string;
  avatar?: string;
  preferences?: Partial<UserPreferences>;
}

export interface AvatarUploadResponse {
  url: string;
  filename: string;
}

export const DEFAULT_PREFERENCES: UserPreferences = {
  profileVisibility: 'connections',
  showEmail: false,
  showAvatar: true,
  emailNotifications: true,
  pushNotifications: false,
  theme: 'auto'
};