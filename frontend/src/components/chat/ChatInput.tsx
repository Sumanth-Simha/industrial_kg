import { useEffect, useRef, useState, type KeyboardEvent } from "react";
import { ArrowUp, Square } from "lucide-react";
import { cn } from "@/lib/utils";

interface Props {
  onSend: (text: string) => void;
  disabled?: boolean;
  loading?: boolean;
  onStop?: () => void;
}

export function ChatInput({ onSend, disabled, loading, onStop }: Props) {
  const [value, setValue] = useState("");
  const ref = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    ref.current?.focus();
  }, []);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = Math.min(el.scrollHeight, 200) + "px";
  }, [value]);

  function submit() {
    const t = value.trim();
    if (!t || disabled) return;
    onSend(t);
    setValue("");
    requestAnimationFrame(() => ref.current?.focus());
  }

  function onKey(e: KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      submit();
    }
  }

  const canSend = value.trim().length > 0 && !disabled;

  return (
    <div className="w-full max-w-3xl mx-auto px-4 pb-4">
      <div className="glass rounded-2xl p-2 pl-4 flex items-end gap-2 focus-within:border-primary/50 transition-colors">
        <textarea
          ref={ref}
          rows={1}
          value={value}
          onChange={(e) => setValue(e.target.value)}
          onKeyDown={onKey}
          placeholder="Ask about machines, failures, maintenance, sensors..."
          className="flex-1 resize-none bg-transparent outline-none text-sm placeholder:text-muted-foreground/70 py-2.5 max-h-[200px] scrollbar-thin"
        />
        {loading ? (
          <button
            onClick={onStop}
            className="h-9 w-9 shrink-0 rounded-xl bg-destructive/80 text-destructive-foreground inline-flex items-center justify-center hover:brightness-110 transition"
            aria-label="Stop"
          >
            <Square size={14} fill="currentColor" />
          </button>
        ) : (
          <button
            onClick={submit}
            disabled={!canSend}
            className={cn(
              "h-9 w-9 shrink-0 rounded-xl inline-flex items-center justify-center transition",
              canSend
                ? "bg-primary text-primary-foreground hover:brightness-110 glow-primary"
                : "bg-secondary text-muted-foreground cursor-not-allowed",
            )}
            aria-label="Send"
          >
            <ArrowUp size={16} />
          </button>
        )}
      </div>
      <div className="mt-2 text-center text-[11px] text-muted-foreground">
        Enter to send · Shift+Enter for newline
      </div>
    </div>
  );
}
