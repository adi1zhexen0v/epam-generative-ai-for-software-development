import classNames from "classnames";
import type { Source } from "@/types/chat";
import { formatSourceLabel } from "@/utils/utils";

interface ClueStickerProps {
  source: Source;
  rotation: string;
  isSelected: boolean;
  onClick: () => void;
}

export default function ClueSticker({ source, rotation, isSelected, onClick }: ClueStickerProps) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={classNames(
        "relative flex cursor-pointer flex-col gap-1.5 rounded-md border-[2.5px] border-ink-deep px-2.5 pt-4.5 pb-3 text-left text-ink",
        rotation,
        isSelected ? "bg-mustard shadow-toon-xl" : "bg-cream shadow-toon-sm"
      )}
    >
      <span className="absolute -top-2.25 left-1/2 -ml-2 size-4 rounded-full border-[2.5px] border-ink-deep bg-pin" />
      <span className="font-display text-[22px] leading-none">#{source.number}</span>
      <span className="font-mono text-[10px] leading-tight font-medium">{formatSourceLabel(source)}</span>
      <span className="font-serif text-[13px] leading-[1.2] font-semibold">{source.title}</span>
    </button>
  );
}
