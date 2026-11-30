import UserAvatar from "@/components/chat/UserAvatar";

interface UserMessageProps {
  text: string;
}

export default function UserMessage({ text }: UserMessageProps) {
  return (
    <div className="flex items-end justify-end gap-3.5 pl-20">
      <div className="rounded-[22px_22px_6px_22px] border-3 border-ink bg-moss px-5 py-3.5 font-serif text-lg leading-[1.45] font-medium text-pretty text-cream shadow-toon-md">
        {text}
      </div>
      <UserAvatar />
    </div>
  );
}
