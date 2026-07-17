import { useState } from "react";
import { Check, Copy, RefreshCw, Timer } from "lucide-react";

interface Props {
  content: string;
  executionTime?: number;
  onRegenerate?: () => void;
}

export function MessageToolbar({ content, executionTime, onRegenerate }: Props) {
  const [copied, setCopied] = useState(false);

  async function copy() {
    try {
      await navigator.clipboard.writeText(content);
      setCopied(true);
      setTimeout(() => setCopied(false), 1200);
    } catch { /* ignore */ }
  }

  return (
    <div className="mt-2 flex items-center gap-1.5 text-xs text-muted-foreground">
      <button
        onClick={copy}
        className="inline-flex items-center gap-1 rounded-md px-2 py-1 hover:bg-surface-2 hover:text-foreground transition"
      >
        {copied ? <Check size={12} className="text-success" /> : <Copy size={12} />}
        {copied ? "Copied" : "Copy"}
      </button>
      {onRegenerate && (
        <button
          onClick={onRegenerate}
          className="inline-flex items-center gap-1 rounded-md px-2 py-1 hover:bg-surface-2 hover:text-foreground transition"
        >
          <RefreshCw size={12} /> Regenerate
        </button>
      )}
      {typeof executionTime === "number" && (
        <span className="ml-auto inline-flex items-center gap-1 rounded-md bg-primary/10 text-primary-glow px-2 py-1 font-mono">
          <Timer size={12} /> {executionTime.toFixed(2)}s
        </span>
      )}
    </div>
  );
}
