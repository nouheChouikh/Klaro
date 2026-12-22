import { Component, signal } from '@angular/core';

import { Chat } from './components/chat/chat';
import { Sidebar } from './components/sidebar/sidebar';
import { CourseDocument } from './models/course-document';

@Component({
  imports: [Sidebar, Chat],
  selector: 'app-root',
  styleUrl: './app.css',
  templateUrl: './app.html',
})
export class App {
  // The single source of truth: the document selected in the sidebar. null = none yet
  protected selectedDocument = signal<CourseDocument | null>(null);
}
