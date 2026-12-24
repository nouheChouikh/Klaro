import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';

import { CourseDocument } from '../models/course-document';
import { QuestionReply } from '../models/question-reply';

// The address of the FastAPI server
const BACKEND_URL = 'http://localhost:8000';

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

  // Prepare the request DELETE /documents/3: the backend deletes the document everywhere
  // void: the backend sends nothing back (204)
  deleteDocument(documentId: number) {
    return this.http.delete<void>(`${BACKEND_URL}/documents/${documentId}`);
  }

  // The address of a document's PDF. Not a request: the iframe loads it by itself
  getPdfUrl(documentId: number) {
    return `${BACKEND_URL}/documents/${documentId}/pdf`;
  }

  // Prepare the request POST /questions
  // The two names must match QuestionRequest in FastAPI: document_id and question
  askQuestion(documentId: number, question: string) {
    const questionRequest = { document_id: documentId, question: question };
    return this.http.post<QuestionReply>(`${BACKEND_URL}/questions`, questionRequest);
  }

  // Find the text to show when a request failed
  getErrorMessage(error: HttpErrorResponse) {
    // Status 0: no reply reached the page, usually because the backend is not running
    if (error.status === 0) {
      return 'Cannot reach the backend. Check that it is running.';
    }
    // Our backend puts its message in "detail", like in /docs
    return error.error.detail;
  }
}
