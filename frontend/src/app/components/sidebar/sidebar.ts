import { HttpErrorResponse } from '@angular/common/http';
import { Component, OnInit, inject, input, output, signal } from '@angular/core';

import { CourseDocument } from '../../models/course-document';
import { BackendClient } from '../../services/backend-client';

@Component({
  selector: 'app-sidebar',
  templateUrl: './sidebar.html',
  styleUrl: './sidebar.css',
})
export class Sidebar implements OnInit {
  private backendClient = inject(BackendClient);

  // No "private" or "protected": the parent (App) must reach the output and the input
  // Sent up to App when a document name is clicked
  documentSelected = output<CourseDocument>();
  // Given back by App (single source of truth): the selected document, so its name is painted grey. null = none yet
  selectedDocument = input<CourseDocument | null>(null);

  // The documents shown in the sidebar: empty until the backend replies
  protected documents = signal<CourseDocument[]>([]);
  // True while the backend reads the uploaded PDF
  protected isUploading = signal(false);
  // The message shown in red: empty when there is no error
  protected errorMessage = signal('');

  // Angular runs this once, when the sidebar is created
  ngOnInit() {
    const request = this.backendClient.loadDocuments();
    // subscribe sends the request, then runs this code when the reply arrives
    request.subscribe((loadedDocuments) => {
      this.documents.set(loadedDocuments);
    });
  }

  // True for the selected document: its name is painted grey
  protected isSelected(document: CourseDocument) {
    const selectedDocument = this.selectedDocument();
    return selectedDocument !== null && selectedDocument.id === document.id;
  }

  // Runs when a file was chosen in the file window
  protected uploadChosenFile(fileInput: HTMLInputElement) {
    const chosenFiles = fileInput.files;
    // files is null or empty when no file was chosen
    if (chosenFiles === null || chosenFiles.length === 0) {
      return;
    }
    const pdf = chosenFiles[0];
    // Empty the input, so choosing the same file again still runs (change)
    fileInput.value = '';

    this.errorMessage.set('');
    this.isUploading.set(true);
    const request = this.backendClient.uploadDocument(pdf);
    request.subscribe({
      // The backend saved the PDF and replied with its id and name
      next: (savedDocument) => {
        // A new list: the old documents, then the new one
        this.documents.update((documents) => [...documents, savedDocument]);
        this.isUploading.set(false);
      },
      // The backend refused the file, or could not be reached
      error: (error: HttpErrorResponse) => {
        this.errorMessage.set(this.getErrorMessage(error));
        this.isUploading.set(false);
      },
    });
  }

  // Find the text to show when the upload failed
  private getErrorMessage(error: HttpErrorResponse) {
    // Status 0: no reply reached the page, usually because the backend is not running
    if (error.status === 0) {
      return 'Cannot reach the backend. Check that it is running.';
    }
    // Our backend puts its message in "detail", like in /docs
    return error.error.detail;
  }
}
