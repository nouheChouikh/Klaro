import { QuestionReply } from './question-reply';

// One question in the chat, with its reply or its error
// Still thinking = no reply and no error yet
export interface ChatMessage {
  question: string;
  // null while the backend is still answering, or when it failed
  reply: QuestionReply | null;
  // '' when there is no error
  errorMessage: string;
}
