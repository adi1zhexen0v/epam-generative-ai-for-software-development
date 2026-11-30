import { POPULAR_QUESTIONS } from "@/utils/consts";

interface SidebarProps {
  isLoading: boolean;
  onAsk: (question: string) => void;
  onNewChat: () => void;
}

export default function Sidebar({ isLoading, onAsk, onNewChat }: SidebarProps) {
  return (
    <aside className="-my-3.5 flex flex-col gap-6 bg-forest pt-7.5 pr-4.5 pb-6 pl-5 text-parchment">
      <div className="flex items-center gap-2.5">
        <span className="flex size-9.5 items-center justify-center rounded-full border-3 border-ink-deep bg-mustard font-display text-2xl leading-none text-ink shadow-deep-sm">
          ?
        </span>
        <span className="font-display text-[22px] leading-none tracking-[.01em] text-paper">Mystery Archives</span>
      </div>
      <button
        type="button"
        disabled={isLoading}
        onClick={onNewChat}
        className="flex cursor-pointer justify-between rounded-xl border-3 border-ink-deep bg-mustard px-3.5 py-2.75 font-display text-base leading-none tracking-[.03em] text-ink shadow-deep-md active:translate-0.5 active:shadow-deep-xs disabled:cursor-not-allowed disabled:opacity-60"
      >
        <span>New chat</span>
        <span>+</span>
      </button>
      <div className="flex flex-col gap-1.5">
        <div className="px-1 pb-2 font-mono text-[11px] leading-none font-medium tracking-[.1em] text-sage">
          POPULAR QUESTIONS
        </div>
        {POPULAR_QUESTIONS.map((question) => (
          <button
            key={question}
            type="button"
            disabled={isLoading}
            onClick={() => onAsk(question)}
            className="cursor-pointer rounded-[10px] border-[2.5px] border-transparent px-2.75 py-2.25 text-left font-serif text-sm leading-[1.3] hover:border-fern disabled:cursor-not-allowed disabled:opacity-60"
          >
            {question}
          </button>
        ))}
      </div>
    </aside>
  );
}
