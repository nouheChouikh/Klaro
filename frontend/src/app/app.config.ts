import {
  ApplicationConfig,
  inject,
  provideAppInitializer,
  provideBrowserGlobalErrorListeners,
} from '@angular/core';

import { ThemeSwitcher } from './services/theme-switcher';

export const appConfig: ApplicationConfig = {
  providers: [
    provideBrowserGlobalErrorListeners(),
    // Runs once when the app starts. Asking for ThemeSwitcher makes Angular create it,
    // and creating it applies the saved theme before the components are shown
    provideAppInitializer(() => {
      inject(ThemeSwitcher);
    }),
  ],
};
