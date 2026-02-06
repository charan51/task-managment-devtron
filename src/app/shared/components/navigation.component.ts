import { Component, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Router } from '@angular/router';

interface NavItem {
  path: string;
  label: string;
  icon: string;
}

@Component({
  selector: 'app-navigation',
  standalone: true,
  imports: [CommonModule, RouterModule],
  template: `
    <nav class="sidebar">
      <div class="sidebar-header">
        <h2>delhi</h2>
      </div>
      
      <ul class="nav-list">
        @for (item of navItems(); track item.path) {
          <li class="nav-item">
            <a 
              [routerLink]="'/' + item.path"
              routerLinkActive="active"
              class="nav-link"
            >
              <span class="nav-icon">{{ item.icon }}</span>
              <span class="nav-label">{{ item.label }}</span>
            </a>
          </li>
        }
      </ul>
      
      <div class="sidebar-footer">
        <button (click)="logout()" class="logout-btn">
          <span class="nav-icon">🚪</span>
          <span class="nav-label">Logout</span>
        </button>
      </div>
    </nav>
  `,
  styles: [`
    .sidebar {
      display: flex;
      flex-direction: column;
      height: 100vh;
      width: 250px;
      background: var(--color-surface);
      border-right: 1px solid var(--color-border);
    }
    
    .sidebar-header {
      padding: 1.5rem;
      border-bottom: 1px solid var(--color-border);
    }
    
    .sidebar-header h2 {
      margin: 0;
      font-size: 1.25rem;
      color: var(--color-primary);
    }
    
    .nav-list {
      flex: 1;
      list-style: none;
      padding: 1rem 0;
      margin: 0;
      overflow-y: auto;
    }
    
    .nav-item {
      margin-bottom: 0.25rem;
    }
    
    .nav-link {
      display: flex;
      align-items: center;
      padding: 0.75rem 1.5rem;
      color: var(--color-text-primary);
      text-decoration: none;
      transition: all 0.2s;
    }
    
    .nav-link:hover {
      background: var(--color-hover);
    }
    
    .nav-link.active {
      background: var(--color-primary);
      color: white;
    }
    
    .nav-icon {
      font-size: 1.25rem;
      margin-right: 0.75rem;
    }
    
    .nav-label {
      font-size: 0.875rem;
      font-weight: 500;
    }
    
    .sidebar-footer {
      padding: 1rem;
      border-top: 1px solid var(--color-border);
    }
    
    .logout-btn {
      display: flex;
      align-items: center;
      width: 100%;
      padding: 0.75rem 1rem;
      background: transparent;
      border: none;
      color: var(--color-text-primary);
      cursor: pointer;
      transition: all 0.2s;
      border-radius: 0.5rem;
    }
    
    .logout-btn:hover {
      background: var(--color-hover);
    }
  `]
})
export class NavigationComponent {
  // All navigation items - AUTO-GENERATED from modules
  navItems = signal<NavItem[]>([
    { path: 'userprofile', label: 'Userprofile', icon: '👤' },
  { path: 'taskmanagement', label: 'Taskmanagement', icon: '✅' },
  { path: 'dashboard', label: 'Dashboard', icon: '📊' },
  { path: 'admindashboard', label: 'Admindashboard', icon: '📊' },
  { path: 'notifications', label: 'Notifications', icon: '💬' }
  ]);
  
  constructor(private router: Router) {}
  
  logout() {
    // Clear auth token
    localStorage.removeItem('auth_token');
    // Navigate to login
    this.router.navigate(['/auth/login']);
  }
}
