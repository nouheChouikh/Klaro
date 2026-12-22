import { Component, input } from '@angular/core';

import { CourseDocument } from '../../models/course-document';

@Component({
  imports: [],
  selector: 'app-chat',
  styleUrl: './chat.css',
  templateUrl: './chat.html',
})
export class Chat {
  // Given by App: the document selected in the sidebar, the only course the chat searches
  // null = none selected yet. No "private" or "protected": App must reach it
  selectedDocument = input<CourseDocument | null>(null);
}
