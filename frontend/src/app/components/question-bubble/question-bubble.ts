import { Component, input } from '@angular/core';

@Component({
  imports: [],
  selector: 'app-question-bubble',
  styleUrl: './question-bubble.css',
  templateUrl: './question-bubble.html',
})
export class QuestionBubble {
  // Given by the parent (Chat): the question to show
  // required: Angular gives an error if the parent forgets to give it
  question = input.required<string>();
}
