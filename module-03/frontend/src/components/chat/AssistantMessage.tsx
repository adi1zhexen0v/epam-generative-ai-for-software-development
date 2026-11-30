import { useState, type MouseEvent } from "react";
import Markdown, { type Components } from "react-markdown";
import classNames from "classnames";
import ArchiveAvatar from "@/components/chat/ArchiveAvatar";
import CitationButton from "@/components/chat/CitationButton";
import type { Message } from "@/types/chat";
import { formatSeconds, linkCitations } from "@/utils/utils";

interface AssistantMessageProps {
  message: Message;
  isSelected: boolean;
  selectedSourceNumber: number | null;
  onSelect: (message: Message) => void;
  onSelectSource: (message: Message, number: number) => void;
}

export default function AssistantMessage({
  message,
  isSelected,
  selectedSourceNumber,
  onSelect,
  onSelectSource
}: AssistantMessageProps) {
  const [isCopied, setCopied] = useState(false);

  const clueCount = message.sources.length;
  const clueText = clueCount === 0 ? "no clues" : `found ${clueCount} ${clueCount === 1 ? "clue" : "clues"}`;

  const components: Components = {
    a: ({ href, children }) => {
      if (href?.startsWith("#cite-")) {
        const number = Number(href.replace("#cite-", ""));
        return (
          <CitationButton
            number={number}
            isActive={isSelected && number === selectedSourceNumber}
            onClick={() => onSelectSource(message, number)}
          />
        );
      }
      return (
        <a href={href} target="_blank" rel="noreferrer" className="underline underline-offset-2 hover:text-rust">
          {children}
        </a>
      );
    }
  };

  async function handleCopy(event: MouseEvent<HTMLButtonElement>) {
    event.stopPropagation();
    await navigator.clipboard.writeText(message.text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  }

  return (
    <div className="flex items-start gap-3.5 pr-6">
      <ArchiveAvatar />
      <div
        onClick={() => onSelect(message)}
        className={classNames(
          "flex min-w-0 flex-1 cursor-pointer flex-col gap-3 rounded-[6px_24px_24px_24px] border-3 border-ink bg-cream px-6 pt-4.5 pb-5.5",
          isSelected ? "shadow-toon-lg" : "shadow-toon-sm"
        )}
      >
        <div className="flex items-center justify-between gap-3">
          <span className="font-display text-[17px] leading-none tracking-[.03em] text-moss">The Archive</span>
          <div className="flex items-center gap-2.5">
            {message.seconds !== null && (
              <span className="font-mono text-[11px] leading-none text-muted">{formatSeconds(message.seconds)}</span>
            )}
            <span className="rounded-full border-2 border-ink bg-mustard px-2 py-1 font-mono text-[11px] leading-none font-medium">
              {clueText}
            </span>
          </div>
        </div>
        <div className="markdown">
          <Markdown components={components}>{linkCitations(message.text, message.sources)}</Markdown>
        </div>
        <button
          type="button"
          onClick={handleCopy}
          className="cursor-pointer self-end font-mono text-[11px] leading-none text-muted hover:text-ink"
        >
          {isCopied ? "Copied" : "Copy"}
        </button>
      </div>
    </div>
  );
}
