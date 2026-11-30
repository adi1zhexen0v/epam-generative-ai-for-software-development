import ClueDetail from "@/components/evidence/ClueDetail";
import ClueSticker from "@/components/evidence/ClueSticker";
import type { Message } from "@/types/chat";
import { STICKER_ROTATIONS } from "@/utils/consts";

interface EvidenceBoardProps {
  message: Message | null;
  selectedSourceNumber: number | null;
  onSelectSource: (message: Message, number: number) => void;
}

export default function EvidenceBoard({ message, selectedSourceNumber, onSelectSource }: EvidenceBoardProps) {
  const sources = message?.sources ?? [];
  const selectedSource = sources.find((source) => source.number === selectedSourceNumber) ?? null;
  const emptyText = message ? "No clues pinned for this answer." : "No clues yet. Ask a question to pin evidence.";

  return (
    <aside className="flex min-h-0 flex-col overflow-hidden rounded-[18px] border-3 border-ink-deep bg-pine">
      <div className="flex items-baseline justify-between px-5.5 pt-5 pb-2">
        <span className="font-display text-[22px] leading-none tracking-[.04em] text-paper">EVIDENCE BOARD</span>
        <span className="font-mono text-[11px] leading-none font-medium text-mist">{sources.length} pinned</span>
      </div>
      {message && sources.length > 0 && (
        <div className="grid grid-cols-3 gap-3.5 px-5.5 pt-5.5 pb-2.5">
          {sources.map((source, index) => (
            <ClueSticker
              key={source.number}
              source={source}
              rotation={STICKER_ROTATIONS[index % STICKER_ROTATIONS.length]}
              isSelected={source.number === selectedSourceNumber}
              onClick={() => onSelectSource(message, source.number)}
            />
          ))}
        </div>
      )}
      {selectedSource ? (
        <ClueDetail source={selectedSource} />
      ) : (
        <div className="px-5.5 pt-6 font-serif text-[15px] leading-[1.7] text-mist italic">{emptyText}</div>
      )}
    </aside>
  );
}
