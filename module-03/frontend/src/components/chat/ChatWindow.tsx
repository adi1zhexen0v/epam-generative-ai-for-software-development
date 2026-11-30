import { useEffect, useRef } from "react";
import AssistantMessage from "@/components/chat/AssistantMessage";
import ChatInput from "@/components/chat/ChatInput";
import StatusMessage from "@/components/chat/StatusMessage";
import UserMessage from "@/components/chat/UserMessage";
import type { Message } from "@/types/chat";
import { GREETING } from "@/utils/consts";

interface ChatWindowProps {
  messages: Message[];
  isLoading: boolean;
  isError: boolean;
  selectedMessage: Message | null;
  selectedSourceNumber: number | null;
  onSend: (question: string) => void;
  onSelectMessage: (message: Message) => void;
  onSelectSource: (message: Message, number: number) => void;
}

export default function ChatWindow({
  messages,
  isLoading,
  isError,
  selectedMessage,
  selectedSourceNumber,
  onSend,
  onSelectMessage,
  onSelectSource
}: ChatWindowProps) {
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading, isError]);

  return (
    <main className="flex min-h-0 flex-col overflow-hidden rounded-[18px] border-3 border-ink-deep bg-paper text-ink">
      <div className="scrollbar flex min-h-0 flex-1 flex-col gap-6 overflow-auto px-8 pt-7 pb-4.5">
        {messages.length === 0 && <StatusMessage text={GREETING} />}
        {messages.map((message) =>
          message.role === "user" ? (
            <UserMessage key={message.id} text={message.text} />
          ) : (
            <AssistantMessage
              key={message.id}
              message={message}
              isSelected={message.id === selectedMessage?.id}
              selectedSourceNumber={selectedSourceNumber}
              onSelect={onSelectMessage}
              onSelectSource={onSelectSource}
            />
          )
        )}
        {isLoading && <StatusMessage text="Searching the archive" isLoading />}
        {isError && <StatusMessage text="The archive is unreachable. Try again." isError />}
        <div ref={endRef} />
      </div>
      <ChatInput isLoading={isLoading} onSend={onSend} />
    </main>
  );
}
