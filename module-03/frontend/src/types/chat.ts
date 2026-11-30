export interface Source {
  number: number;
  title: string;
  type: string;
  section: string;
  season: number | null;
  episode: number | null;
  url: string;
  chunk_id: string;
  content: string;
}

export interface ChatResponse {
  answer: string;
  sources: Source[];
}

export interface Message {
  id: string;
  role: "user" | "assistant";
  text: string;
  sources: Source[];
  seconds: number | null;
}
