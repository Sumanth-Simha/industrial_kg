import { createFileRoute } from "@tanstack/react-router";
import { useEffect, useMemo, useRef, useState } from "react";
import { Sidebar } from "@/components/chat/Sidebar";
import { Navbar } from "@/components/chat/Navbar";
import { EmptyState } from "@/components/chat/EmptyState";
import { ChatMessage } from "@/components/chat/ChatMessage";
import { ChatInput } from "@/components/chat/ChatInput";
import type { ChatMessage as Msg, ChatThread } from "@/components/chat/types";
import { askQuestion } from "@/services/api";
import {
  applyDocumentPreferences,
  loadChatState,
  loadSettings,
  saveChatState,
} from "@/lib/app-storage";

export const Route = createFileRoute("/chat")({
  component: ChatPage,
});

function newThread(): ChatThread {
  return {
    id: crypto.randomUUID(),
    title: "New chat",
    messages: [],
    updatedAt: Date.now(),
  };
}

function ChatPage() {
  const [settings] = useState(() => loadSettings());
  const [threads, setThreads] = useState<ChatThread[]>(() => {
    const saved = loadChatState();
    return saved.threads.length > 0 ? saved.threads : [newThread()];
  });
  const [activeId, setActiveId] = useState<string>(() => {
    const saved = loadChatState();
    return saved.activeId ?? saved.threads[0]?.id ?? crypto.randomUUID();
  });
  const [collapsed, setCollapsed] = useState(false);
  const [loading, setLoading] = useState(false);
  const abortRef = useRef<AbortController | null>(null);
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    applyDocumentPreferences(settings);
  }, [settings]);

  const active = useMemo(
    () => threads.find((t) => t.id === activeId) ?? threads[0],
    [threads, activeId],
  );
  const lastMessageLoading = active?.messages[active.messages.length - 1]?.loading;

  useEffect(() => {
    if (!settings.autoScroll) return;
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [active?.messages.length, lastMessageLoading, settings.autoScroll]);

  useEffect(() => {
    saveChatState({ threads, activeId });
  }, [threads, activeId]);

  useEffect(() => {
    const onChatCleared = () => {
      const fresh = newThread();
      setThreads([fresh]);
      setActiveId(fresh.id);
    };

    window.addEventListener("industrial-kg-chat-history-cleared", onChatCleared);
    return () => window.removeEventListener("industrial-kg-chat-history-cleared", onChatCleared);
  }, []);

  function updateThread(id: string, updater: (t: ChatThread) => ChatThread) {
    setThreads((prev) => prev.map((t) => (t.id === id ? updater(t) : t)));
  }

  async function send(text: string, replaceLastAssistant = false) {
    const threadId = activeId;
    const userMsg: Msg = {
      id: crypto.randomUUID(),
      role: "user",
      content: text,
      createdAt: Date.now(),
    };
    const loadingMsg: Msg = {
      id: crypto.randomUUID(),
      role: "assistant",
      content: "",
      createdAt: Date.now(),
      loading: true,
    };

    updateThread(threadId, (t) => {
      const messages = replaceLastAssistant
        ? [
            ...t.messages.filter(
              (m, i) => !(m.role === "assistant" && i === t.messages.length - 1),
            ),
            loadingMsg,
          ]
        : [...t.messages, userMsg, loadingMsg];
      return {
        ...t,
        title: t.messages.length === 0 ? text.slice(0, 40) : t.title,
        messages,
        updatedAt: Date.now(),
      };
    });

    setLoading(true);
    abortRef.current = new AbortController();

    try {
      const res = await askQuestion(text);
      updateThread(threadId, (t) => ({
        ...t,
        messages: t.messages.map((m) =>
          m.id === loadingMsg.id
            ? {
                ...m,
                loading: false,
                content: res.answer || "_No answer returned._",
                cypher: res.cypher,
                records: res.records,
                executionTime: res.execution_time,
              }
            : m,
        ),
      }));
    } catch (err) {
      const message = err instanceof Error ? err.message : "Request failed";
      updateThread(threadId, (t) => ({
        ...t,
        messages: t.messages.map((m) =>
          m.id === loadingMsg.id
            ? {
                ...m,
                loading: false,
                content: `⚠️ Unable to reach the Knowledge Graph service.\n\n\`${message}\``,
                error: message,
              }
            : m,
        ),
      }));
    } finally {
      setLoading(false);
      abortRef.current = null;
    }
  }

  function regenerate() {
    const msgs = active.messages;
    for (let i = msgs.length - 1; i >= 0; i--) {
      if (msgs[i].role === "user") {
        send(msgs[i].content, true);
        return;
      }
    }
  }

  function handleNew() {
    const t = newThread();
    setThreads((prev) => [t, ...prev]);
    setActiveId(t.id);
  }

  function handleDelete(id: string) {
    setThreads((prev) => {
      const next = prev.filter((t) => t.id !== id);
      if (next.length === 0) {
        const t = newThread();
        setActiveId(t.id);
        return [t];
      }
      if (id === activeId) setActiveId(next[0].id);
      return next;
    });
  }

  return (
    <div className="h-screen w-full flex overflow-hidden">
      <Sidebar
        threads={threads}
        activeId={activeId}
        onSelect={setActiveId}
        onNew={handleNew}
        onDelete={handleDelete}
        collapsed={collapsed}
        onToggle={() => setCollapsed((c) => !c)}
      />
      <div
        className="flex-1 flex flex-col min-w-0"
        style={{
          maxWidth:
            settings.chatWidth === "compact"
              ? "960px"
              : settings.chatWidth === "wide"
                ? "none"
                : "1200px",
          marginInline: settings.chatWidth === "wide" ? undefined : "auto",
        }}
      >
        <Navbar />
        <div ref={scrollRef} className="flex-1 overflow-y-auto scrollbar-thin">
          {active.messages.length === 0 ? (
            <EmptyState onPick={(q) => send(q)} />
          ) : (
            <div
              className="px-4 py-8 space-y-6"
              style={{
                maxWidth:
                  settings.chatWidth === "compact"
                    ? 720
                    : settings.chatWidth === "wide"
                      ? 1120
                      : 900,
                marginInline: "auto",
              }}
            >
              {active.messages.map((m, i) => (
                <ChatMessage
                  key={m.id}
                  msg={m}
                  showTimestamp={settings.showTimestamps}
                  onRegenerate={
                    m.role === "assistant" && !m.loading && i === active.messages.length - 1
                      ? regenerate
                      : undefined
                  }
                />
              ))}
            </div>
          )}
        </div>
        <ChatInput
          onSend={(t) => send(t)}
          disabled={loading}
          loading={loading}
          onStop={() => abortRef.current?.abort()}
        />
      </div>
    </div>
  );
}
