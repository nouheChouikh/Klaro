import { Component, computed, inject, input } from '@angular/core';
import { DomSanitizer } from '@angular/platform-browser';

import { CourseDocument } from '../../models/course-document';
import { BackendClient } from '../../services/backend-client';

// How the browser's PDF viewer opens: zoomed to 60%, with its side panel closed.
// Read by the viewer only (the part after # is never sent to the backend).
// Browsers name the side panel option differently, so both names are given: each ignores the other
const VIEWER_OPTIONS = '#zoom=60&navpanes=0&pagemode=none';

@Component({
  imports: [],
  selector: 'app-pdf-viewer',
  styleUrl: './pdf-viewer.css',
  templateUrl: './pdf-viewer.html',
})
export class PdfViewer {
  private backendClient = inject(BackendClient);
  private sanitizer = inject(DomSanitizer);

  // Given by App: the selected document, whose PDF is shown
  // required: App only shows the viewer when a document is selected, so it is never null
  selectedDocument = input.required<CourseDocument>();

  // The PDF's address, for the iframe that shows it
  // Angular blocks any address in an iframe until the code confirms it. This protects apps
  // that show one user's content to others. Here our own code builds the address
  // computed: rebuilt each time another document is selected
  protected pdfUrl = computed(() => {
    const url = this.backendClient.getPdfUrl(this.selectedDocument().id) + VIEWER_OPTIONS;
    return this.sanitizer.bypassSecurityTrustResourceUrl(url);
  });
}
