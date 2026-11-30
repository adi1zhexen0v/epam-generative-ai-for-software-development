import { useState, type FormEvent } from "react";
import UserAvatar from "@/components/chat/UserAvatar";
import { MAX_QUESTION_LENGTH } from "@/utils/consts";

interface ChatInputProps {
  isLoading: boolean;
  onSend: (question: string) => void;
}

export default function ChatInput({ isLoading, onSend }: ChatInputProps) {
  const [question, setQuestion] = useState("");

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!question.trim() || isLoading) {
      return;
    }
    onSend(question);
    setQuestion("");
  }

  return (
    <form onSubmit={handleSubmit} className="px-8 pt-3 pb-5.5">
      <div className="flex items-end gap-3.5">
        <div className="flex flex-1 items-center gap-3 rounded-[22px_22px_6px_22px] border-3 border-ink bg-cream py-2 pr-2 pl-5 shadow-toon-md">
          <input
            type="text"
            value={question}
            maxLength={MAX_QUESTION_LENGTH}
            onChange={(event) => setQuestion(event.target.value)}
            placeholder="Ask the Archive something…"
            className="min-w-0 flex-1 bg-transparent font-serif text-base outline-none placeholder:text-muted placeholder:italic"
          />
          <button
            type="submit"
            disabled={isLoading || !question.trim()}
            className="cursor-pointer rounded-[14px] border-3 border-ink bg-mustard px-5 py-2.5 font-display text-lg leading-none tracking-[.05em] shadow-toon-sm active:translate-0.5 active:shadow-toon-xs disabled:cursor-not-allowed disabled:opacity-60"
          >
            ASK!
          </button>
        </div>
        <UserAvatar />
      </div>
    </form>
  );
}
