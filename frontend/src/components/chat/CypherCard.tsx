import { useState } from "react";
import { ChevronDown, Code2 } from "lucide-react";
import { cn } from "@/lib/utils";

export function CypherCard({ cypher }: { cypher: string }) {
  const [open, setOpen] = useState(false);
  if (!cypher) return null;
  return (
    <div className="mt-3 rounded-lg border border-border bg-surface/60 overflow-hidden">
      <button
        onClick={() => setOpen((o) => !o)}
        className="w-full flex items-center gap-2 px-3 py-2 text-xs font-medium hover:bg-surface-2 transition"
      >
        <Code2 size={13} className="text-primary-glow" />
        Generated Cypher Query
        <ChevronDown
          size={13}
          className={cn("ml-auto transition-transform", open && "rotate-180")}
        />
      </button>
      {open && (
        <pre className="px-4 py-3 text-[12px] font-mono text-foreground/90 bg-black/30 overflow-x-auto scrollbar-thin">
          <code>{cypher}</code>
        </pre>
      )}
    </div>
  );
}
