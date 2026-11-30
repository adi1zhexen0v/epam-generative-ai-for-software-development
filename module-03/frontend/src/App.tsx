import ChatWindow from "@/components/chat/ChatWindow";
import EvidenceBoard from "@/components/evidence/EvidenceBoard";
import Sidebar from "@/components/layout/Sidebar";
import { useChat } from "@/hooks/useChat";

export default function App() {
  const chat = useChat();

  return (
    <div className="grid h-screen min-w-275 grid-cols-[240px_minmax(0,1fr)_420px] gap-3.5 overflow-hidden bg-night py-3.5 pr-3.5">
      <Sidebar isLoading={chat.isLoading} onAsk={chat.sendQuestion} onNewChat={chat.newChat} />
      <ChatWindow
        messages={chat.messages}
        isLoading={chat.isLoading}
        isError={chat.isError}
        selectedMessage={chat.selectedMessage}
        selectedSourceNumber={chat.selectedSourceNumber}
        onSend={chat.sendQuestion}
        onSelectMessage={chat.selectMessage}
        onSelectSource={chat.selectSource}
      />
      <EvidenceBoard
        message={chat.selectedMessage}
        selectedSourceNumber={chat.selectedSourceNumber}
        onSelectSource={chat.selectSource}
      />
    </div>
  );
}
