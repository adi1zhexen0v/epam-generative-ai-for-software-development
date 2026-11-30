import { useState } from "react";
import { askQuestion } from "@/services/api";
import type { Message } from "@/types/chat";

export function useChat() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setLoading] = useState(false);
  const [isError, setError] = useState(false);
  const [selectedMessageId, setSelectedMessageId] = useState<string | null>(null);
  const [selectedSourceNumber, setSelectedSourceNumber] = useState<number | null>(null);

  const selectedMessage = messages.find((message) => message.id === selectedMessageId) ?? null;

  function selectMessage(message: Message) {
    setSelectedMessageId(message.id);
    setSelectedSourceNumber(message.sources[0]?.number ?? null);
  }

  function selectSource(message: Message, number: number) {
    setSelectedMessageId(message.id);
    setSelectedSourceNumber(number);
  }

  async function sendQuestion(question: string) {
    const text = question.trim();
    if (!text || isLoading) {
      return;
    }

    const userMessage: Message = {
      id: crypto.randomUUID(),
      role: "user",
      text,
      sources: [],
      seconds: null
    };
    setMessages((previous) => [...previous, userMessage]);
    setError(false);
    setLoading(true);

    const startedAt = performance.now();
    try {
      const response = await askQuestion(text);
      const assistantMessage: Message = {
        id: crypto.randomUUID(),
        role: "assistant",
        text: response.answer,
        sources: response.sources,
        seconds: (performance.now() - startedAt) / 1000
      };
      setMessages((previous) => [...previous, assistantMessage]);
      selectMessage(assistantMessage);
    } catch (error) {
      console.log("Error:", error);
      setError(true);
    } finally {
      setLoading(false);
    }
  }

  function newChat() {
    setMessages([]);
    setError(false);
    setSelectedMessageId(null);
    setSelectedSourceNumber(null);
  }

  return {
    messages,
    isLoading,
    isError,
    selectedMessage,
    selectedSourceNumber,
    sendQuestion,
    newChat,
    selectMessage,
    selectSource
  };
}
