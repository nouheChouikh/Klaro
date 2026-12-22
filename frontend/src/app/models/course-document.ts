// A document as the page knows it: only its id and its name, never the PDF file itself
// The backend replies with this shape:
// - GET /documents: a list of them
// - POST /documents: one, after it has saved the PDF we sent
export interface CourseDocument {
  id: number;
  name: string;
}
