import type { Source } from "@/types/chat";
import { formatSourceLabel } from "@/utils/utils";

interface ClueDetailProps {
  source: Source;
}

export default function ClueDetail({ source }: ClueDetailProps) {
  return (
    <div className="scrollbar mx-4 mt-3.5 flex min-h-0 flex-1 flex-col gap-3 overflow-auto rounded-t-[14px] border-3 border-ink-deep bg-cream p-4.5 text-ink">
      <span className="font-display text-sm leading-none tracking-[.05em] text-moss">
        Clue #{source.number} · {formatSourceLabel(source)}
      </span>
      <span className="font-serif text-[21px] leading-[1.2] font-semibold">{source.title}</span>
      <p className="font-serif text-[15px] leading-[1.7] whitespace-pre-line">{source.content}</p>
      <a
        href={source.url}
        target="_blank"
        rel="noreferrer"
        className="self-start rounded-[10px] border-[2.5px] border-ink px-3 py-2.25 font-display text-sm leading-none tracking-[.04em] shadow-toon-sm hover:bg-mustard"
      >
        OPEN ON FANDOM WIKI ↗
      </a>
      <span className="mt-auto font-mono text-[11px] leading-[1.5] text-soot">
        {source.section} · chunk {source.chunk_id}
      </span>
    </div>
  );
}
