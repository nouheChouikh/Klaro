import { Injectable, signal } from '@angular/core';

// The three themes. Each name matches a block in styles.css (blue is the default, the plain :root)
export type ThemeName = 'blue' | 'dark' | 'warm';

// The name under which the browser's localStorage keeps the chosen theme
const LOCAL_STORAGE_THEME_KEY = 'klaro-theme';

// Switches the app's colours and remembers the choice
// providedIn: 'root' means one instance of ThemeSwitcher, shared by the whole app
@Injectable({ providedIn: 'root' })
export class ThemeSwitcher {
  // The theme in use: the saved one, or blue the very first time. Changed only by chooseTheme
  readonly currentTheme = signal<ThemeName>(this.loadLocalStorageTheme());

  // Angular runs this once, when it creates the ThemeSwitcher: the page takes the saved theme
  constructor() {
    this.applyTheme(this.currentTheme());
  }

  // Runs when a theme is clicked in the settings
  chooseTheme(theme: ThemeName) {
    this.currentTheme.set(theme);
    this.applyTheme(theme);
    localStorage.setItem(LOCAL_STORAGE_THEME_KEY, theme);
  }

  // Writes data-theme="..." on <html>: the browser then uses that theme's block in styles.css
  private applyTheme(theme: ThemeName) {
    document.documentElement.dataset['theme'] = theme;
  }

  // Reads the saved theme. getItem gives null when nothing was saved yet
  private loadLocalStorageTheme(): ThemeName {
    const localStorageTheme = localStorage.getItem(LOCAL_STORAGE_THEME_KEY);
    // Only a known name is used: anything else (null, an old or edited value) gives blue
    if (localStorageTheme === 'dark' || localStorageTheme === 'warm') {
      return localStorageTheme;
    }
    return 'blue';
  }
}
