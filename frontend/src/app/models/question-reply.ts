// What the backend replies to POST /questions
export interface QuestionReply {
  answer: string;
  // The pages the model used for its answer, for example [25, 28]
  pages: number[];
}
