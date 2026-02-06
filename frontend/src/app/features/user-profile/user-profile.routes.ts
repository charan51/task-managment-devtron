import { Routes } from '@angular/router';
import { authGuard } from '@core/guards/auth.guard';

export const userProfileRoutes: Routes = [
  {
    path: '',
    loadComponent: () =>
      import('./pages/profile-page.component').then(
        (m) => m.ProfilePageComponent
      ),
    canActivate: [authGuard],
  },
  {
    path: 'edit',
    loadComponent: () =>
      import('./pages/profile-edit-page.component').then(
        (m) => m.ProfileEditPageComponent
      ),
    canActivate: [authGuard],
  },
];

export default userProfileRoutes;