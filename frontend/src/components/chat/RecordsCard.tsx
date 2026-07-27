import { useState } from "react";
import { ChevronDown, Database } from "lucide-react";
import { cn } from "@/lib/utils";

export function RecordsCard({ records }: { records: unknown[] }) {
  const [open, setOpen] = useState(false);
  if (!records || records.length === 0) return null;
  return (
    <div className="mt-2 rounded-lg border border-border bg-surface/60 overflow-hidden">
      <button
        onClick={() => setOpen((o) => !o)}
        className="w-full flex items-center gap-2 px-3 py-2 text-xs font-medium hover:bg-surface-2 transition"
      >
        <Database size={13} className="text-primary-glow" />
        Raw Records
        <span className="text-muted-foreground font-normal">({records.length})</span>
        <ChevronDown
          size={13}
          className={cn("ml-auto transition-transform", open && "rotate-180")}
        />
      </button>
      {open && (
        <pre className="px-4 py-3 text-[12px] font-mono text-foreground/90 bg-black/30 overflow-x-auto max-h-80 scrollbar-thin">
          <code>{JSON.stringify(records, null, 2)}</code>
        </pre>
      )}
    </div>
  );
}
