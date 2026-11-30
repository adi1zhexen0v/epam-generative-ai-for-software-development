import type { MouseEvent } from "react";
import classNames from "classnames";

interface CitationButtonProps {
  number: number;
  isActive: boolean;
  onClick: () => void;
}

export default function CitationButton({ number, isActive, onClick }: CitationButtonProps) {
  function handleClick(event: MouseEvent<HTMLButtonElement>) {
    event.stopPropagation();
    onClick();
  }

  return (
    <button
      type="button"
      onClick={handleClick}
      className={classNames(
        "mx-0.5 inline-flex size-6.25 cursor-pointer items-center justify-center rounded-full border-[2.5px] border-ink align-[1px] font-display text-[13px] leading-none",
        isActive ? "bg-amber text-night" : "bg-wheat text-umber"
      )}
    >
      {number}
    </button>
  );
}
