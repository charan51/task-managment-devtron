import { inject } from '@angular/core';
import { Router, UrlTree } from '@angular/router';
import { KeycloakService } from 'keycloak-angular';

export const authGuard = async (): Promise<boolean | UrlTree> => {
  const keycloak = inject(KeycloakService);
  const router = inject(Router);

  try {
    const isLoggedIn = await keycloak.isLoggedIn();
    
    if (!isLoggedIn) {
      await keycloak.login({
        redirectUri: window.location.origin + window.location.pathname
      });
      return false;
    }
    
    return true;
  } catch (error) {
    console.error('Auth guard error:', error);
    return router.createUrlTree(['/error']);
  }
};

export const roleGuard = (roles: string[]) => {
  return async (): Promise<boolean | UrlTree> => {
    const keycloak = inject(KeycloakService);
    const router = inject(Router);

    const hasRole = roles.some(role => keycloak.isUserInRole(role));
    
    if (!hasRole) {
      return router.createUrlTree(['/unauthorized']);
    }
    
    return true;
  };
};
