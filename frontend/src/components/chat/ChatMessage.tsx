import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { User } from "lucide-react";
import type { ChatMessage as Msg } from "./types";
import { Logo } from "@/components/brand/Logo";
import { TypingIndicator } from "./TypingIndicator";
import { MessageToolbar } from "./MessageToolbar";
import { CypherCard } from "./CypherCard";
import { RecordsCard } from "./RecordsCard";

function fmtTime(ts: number) {
  return new Date(ts).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

export function ChatMessage({
  msg,
  onRegenerate,
  showTimestamp = true,
}: {
  msg: Msg;
  onRegenerate?: () => void;
  showTimestamp?: boolean;
}) {
  const isUser = msg.role === "user";

  return (
    <div className="animate-fade-up">
      <div className={`flex gap-3 ${isUser ? "flex-row-reverse" : "flex-row"}`}>
        <div className="shrink-0 mt-0.5">
          {isUser ? (
            <div className="h-8 w-8 rounded-lg bg-secondary text-foreground inline-flex items-center justify-center">
              <User size={16} />
            </div>
          ) : (
            <Logo size={32} />
          )}
        </div>

        <div className={`flex-1 min-w-0 ${isUser ? "flex flex-col items-end" : ""}`}>
          {showTimestamp && (
            <div className={`text-[11px] text-muted-foreground mb-1 ${isUser ? "text-right" : ""}`}>
              {isUser ? "You" : "Assistant"} · {fmtTime(msg.createdAt)}
            </div>
          )}

          <div
            className={
              isUser
                ? "inline-block max-w-[85%] rounded-2xl rounded-tr-sm bg-primary text-primary-foreground px-4 py-2.5 text-sm leading-relaxed whitespace-pre-wrap"
                : "max-w-full text-[15px] leading-relaxed text-foreground/95"
            }
          >
            {msg.loading ? (
              <TypingIndicator />
            ) : isUser ? (
              msg.content
            ) : (
              <div className="markdown-body">
                <ReactMarkdown remarkPlugins={[remarkGfm]}>{msg.content}</ReactMarkdown>
              </div>
            )}
          </div>

          {!isUser && !msg.loading && (
            <>
              <MessageToolbar
                content={msg.content}
                executionTime={msg.executionTime}
                onRegenerate={onRegenerate}
              />
              {msg.cypher && <CypherCard cypher={msg.cypher} />}
              {msg.records && msg.records.length > 0 && <RecordsCard records={msg.records} />}
              {msg.error && <div className="mt-2 text-xs text-destructive">{msg.error}</div>}
            </>
          )}
        </div>
      </div>
    </div>
  );
}
