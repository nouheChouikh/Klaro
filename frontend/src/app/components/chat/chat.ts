import { HttpErrorResponse } from '@angular/common/http';
import { Component, inject, input, linkedSignal, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';

import { ChatMessage } from '../../models/chat-message';
import { CourseDocument } from '../../models/course-document';
import { BackendClient } from '../../services/backend-client';
import { QuestionBubble } from '../question-bubble/question-bubble';
import { ReplyBubble } from '../reply-bubble/reply-bubble';

@Component({
  // FormsModule gives [(ngModel)] and (ngSubmit). The two bubbles are used in chat.html
  imports: [FormsModule, QuestionBubble, ReplyBubble],
  selector: 'app-chat',
  styleUrl: './chat.css',
  templateUrl: './chat.html',
})
export class Chat {
  private backendClient = inject(BackendClient);

  // Given by App: the document selected in the sidebar, the only course the chat searches
  // null = none selected yet. No "private" or "protected": App must reach it
  selectedDocument = input<CourseDocument | null>(null);

  // The questions and replies shown. linkedSignal: we change it with set and update,
  // and it becomes an empty list again each time another document is selected
  protected messages = linkedSignal<CourseDocument | null, ChatMessage[]>({
    source: this.selectedDocument,
    computation: () => [],
  });
  // The text typed in the box, linked to it by [(ngModel)]
  protected typedQuestion = signal('');
  // True while we wait for the backend's reply, so the Send button is disabled
  protected isWaitingForReply = signal(false);

  // Runs on Enter or on the Send button
  protected sendQuestion() {
    const selectedDocument = this.selectedDocument();
    // trim removes the spaces at both ends, like strip() in Python
    const question = this.typedQuestion().trim();
    // Nothing to send without a document or without text
    if (selectedDocument === null || question === '') {
      return;
    }

    // Shown right away: no reply and no error yet, so the reply bubble says "Thinking..."
    const thinkingMessage: ChatMessage = { question: question, reply: null, errorMessage: '' };
    this.messages.update((messages) => [...messages, thinkingMessage]);
    this.typedQuestion.set('');
    this.isWaitingForReply.set(true);

    const request = this.backendClient.askQuestion(selectedDocument.id, question);
    // subscribe does not wait: next or error runs later, when the reply arrives
    request.subscribe({
      next: (reply) => {
        const answeredMessage: ChatMessage = { question: question, reply: reply, errorMessage: '' };
        this.replaceMessage(thinkingMessage, answeredMessage);
        this.isWaitingForReply.set(false);
      },
      error: (error: HttpErrorResponse) => {
        const errorMessage = this.backendClient.getErrorMessage(error);
        const failedMessage: ChatMessage = {
          question: question,
          reply: null,
          errorMessage: errorMessage,
        };
        this.replaceMessage(thinkingMessage, failedMessage);
        this.isWaitingForReply.set(false);
      },
    });
  }

  // Put the new version of a message in the place of the old one, in a new list
  // If another document was selected meanwhile, the list was emptied:
  // the old message is not in it anymore, so the late reply is not shown
  private replaceMessage(oldMessage: ChatMessage, newMessage: ChatMessage) {
    const updatedMessages: ChatMessage[] = [];
    for (const message of this.messages()) {
      // === on objects: the very same message, not only one with the same text
      if (message === oldMessage) {
        updatedMessages.push(newMessage);
      } else {
        updatedMessages.push(message);
      }
    }
    this.messages.set(updatedMessages);
  }
}
