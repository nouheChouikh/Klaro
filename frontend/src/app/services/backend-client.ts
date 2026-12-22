import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';

// The address of the FastAPI server
const BACKEND_URL = 'http://localhost:8000';

// What the backend sends for one document
export interface CourseDocument {
  id: number;
  name: string;
}

// The only file that talks to the backend
// providedIn: 'root' means one BackendClient, shared by the whole app
@Injectable({ providedIn: 'root' })
export class BackendClient {
  private http = inject(HttpClient);

  // Prepare the request GET /documents
  loadDocuments() {
    return this.http.get<CourseDocument[]>(`${BACKEND_URL}/documents`);
  }

  // Prepare the request POST /documents, with the PDF in the form field "pdf"
  // "pdf" must match the parameter name in FastAPI: upload_document(pdf: UploadFile)
  uploadDocument(pdf: File) {
    const form = new FormData();
    form.append('pdf', pdf);
    return this.http.post<CourseDocument>(`${BACKEND_URL}/documents`, form);
  }
}
