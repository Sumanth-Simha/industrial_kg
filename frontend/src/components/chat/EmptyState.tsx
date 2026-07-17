import { Sparkles } from "lucide-react";
import { SuggestionCards } from "./SuggestionCards";
import { Logo } from "@/components/brand/Logo";

export function EmptyState({ onPick }: { onPick: (q: string) => void }) {
  return (
    <div className="flex-1 flex flex-col items-center justify-center px-6 py-10 gap-8">
      <div className="relative">
        <div className="absolute inset-0 rounded-2xl bg-primary/30 blur-2xl" />
        <div className="relative animate-pulse-ring rounded-2xl">
          <Logo size={64} />
        </div>
      </div>

      <div className="text-center max-w-xl">
        <div className="inline-flex items-center gap-1.5 text-xs text-muted-foreground glass rounded-full px-3 py-1">
          <Sparkles size={12} className="text-primary-glow" /> GraphRAG · Neo4j · Predictive Maintenance
        </div>
        <h2 className="mt-4 font-display text-3xl md:text-4xl font-semibold tracking-tight">
          What would you like to know today?
        </h2>
        <p className="mt-2 text-sm text-muted-foreground">
          Ask about machines, failures, sensor readings, SOPs, or maintenance history.
        </p>
      </div>

      <SuggestionCards onPick={onPick} />
    </div>
  );
}
