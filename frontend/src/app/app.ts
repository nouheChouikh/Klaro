import { Component, signal } from '@angular/core';

import { Chat } from './components/chat/chat';
import { PdfViewer } from './components/pdf-viewer/pdf-viewer';
import { Settings } from './components/settings/settings';
import { Sidebar } from './components/sidebar/sidebar';
import { CourseDocument } from './models/course-document';

@Component({
  imports: [Sidebar, Chat, Settings, PdfViewer],
  selector: 'app-root',
  styleUrl: './app.css',
  templateUrl: './app.html',
})
export class App {
  // The single source of truth: the document selected in the sidebar. null = none yet
  protected selectedDocument = signal<CourseDocument | null>(null);
  // True while the settings take the chat's place
  protected isSettingsOpen = signal(false);

  // The gear was clicked: no document stays selected, and the settings replace the chat
  protected openSettings() {
    this.selectedDocument.set(null);
    this.isSettingsOpen.set(true);
  }

  // A document was clicked: it becomes the selected one, and the chat comes back
  protected selectDocument(document: CourseDocument) {
    this.selectedDocument.set(document);
    this.isSettingsOpen.set(false);
  }

  // A document was deleted: if it was the selected one, nothing stays selected,
  // so its chat and its PDF go away. Another selected document stays as it is
  protected unselectDeletedDocument(deletedDocument: CourseDocument) {
    const selectedDocument = this.selectedDocument();
    if (selectedDocument !== null && selectedDocument.id === deletedDocument.id) {
      this.selectedDocument.set(null);
    }
  }
}
