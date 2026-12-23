import { Component, input } from '@angular/core';

import { QuestionReply } from '../../models/question-reply';

@Component({
  imports: [],
  selector: 'app-reply-bubble',
  styleUrl: './reply-bubble.css',
  templateUrl: './reply-bubble.html',
})
export class ReplyBubble {
  // Both given by the parent (Chat). required: Angular gives an error if the parent forgets them
  // The backend's reply: null while it is still answering, or when it failed
  reply = input.required<QuestionReply | null>();
  // '' when there is no error
  errorMessage = input.required<string>();
}
