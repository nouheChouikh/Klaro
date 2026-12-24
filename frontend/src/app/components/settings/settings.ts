import { Component, inject } from '@angular/core';

import { ThemeName, ThemeSwitcher } from '../../services/theme-switcher';

// One theme button: the name ThemeSwitcher knows, and the text shown on the button
interface ThemeChoice {
  name: ThemeName;
  label: string;
}

@Component({
  imports: [],
  selector: 'app-settings',
  styleUrl: './settings.css',
  templateUrl: './settings.html',
})
export class Settings {
  // protected, not private: settings.html must reach it
  protected themeSwitcher = inject(ThemeSwitcher);

  // The three theme buttons, in the order they are shown
  protected themeChoices: ThemeChoice[] = [
    { name: 'blue', label: 'Blue' },
    { name: 'dark', label: 'Dark' },
    { name: 'warm', label: 'Warm' },
  ];
}
