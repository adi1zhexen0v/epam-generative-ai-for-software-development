import classNames from "classnames";
import ArchiveAvatar from "@/components/chat/ArchiveAvatar";

interface StatusMessageProps {
  text: string;
  isLoading?: boolean;
  isError?: boolean;
}

export default function StatusMessage({ text, isLoading = false, isError = false }: StatusMessageProps) {
  return (
    <div className="flex items-start gap-3.5 pr-6">
      <ArchiveAvatar />
      <div
        className={classNames(
          "flex min-w-0 flex-1 flex-col gap-3 rounded-[6px_24px_24px_24px] border-3 bg-cream px-6 pt-4.5 pb-5.5 shadow-toon-lg",
          isError ? "border-rust" : "border-ink"
        )}
      >
        <span className="font-display text-[17px] leading-none tracking-[.03em] text-moss">The Archive</span>
        <p className={classNames("font-serif text-[17.5px] leading-[1.7] text-pretty", { "text-rust": isError })}>
          {text}
          {isLoading && <span className="animate-pulse">…</span>}
        </p>
      </div>
    </div>
  );
}
