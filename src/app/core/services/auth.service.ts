import { Injectable, inject } from '@angular/core';
import { KeycloakService } from 'keycloak-angular';
import { KeycloakProfile } from 'keycloak-js';

@Injectable({
  providedIn: 'root'
})
export class AuthService {
  private keycloak = inject(KeycloakService);

  async getUser(): Promise<KeycloakProfile | null> {
    try {
      return await this.keycloak.loadUserProfile();
    } catch (error) {
      console.error('Error loading user profile:', error);
      return null;
    }
  }

  async getUserRoles(): Promise<string[]> {
    try {
      const token = await this.keycloak.getToken();
      if (!token) return [];
      
      return this.keycloak.getUserRoles();
    } catch (error) {
      console.error('Error getting user roles:', error);
      return [];
    }
  }

  async logout(): Promise<void> {
    await this.keycloak.logout(window.location.origin);
  }

  async getToken(): Promise<string> {
    return await this.keycloak.getToken();
  }

  isUserInRole(role: string): boolean {
    return this.keycloak.isUserInRole(role);
  }
}
