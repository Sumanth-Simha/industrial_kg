import { Zap } from "lucide-react";

export function Navbar() {
  return (
    <header className="h-14 border-b border-border/60 bg-surface/40 backdrop-blur flex items-center px-5">
      <div className="flex items-center gap-3">
        <div className="hidden md:block">
          <h1 className="font-display font-semibold text-[15px] tracking-tight">
            Industrial Knowledge Graph Assistant
          </h1>
          <p className="text-[11px] text-muted-foreground -mt-0.5">Predictive Maintenance AI</p>
        </div>
      </div>
      <div className="ml-auto inline-flex items-center gap-2 text-xs text-muted-foreground glass rounded-full px-3 py-1.5">
        <span className="relative flex h-1.5 w-1.5">
          <span className="absolute inline-flex h-full w-full rounded-full bg-success opacity-70 animate-ping" />
          <span className="relative inline-flex h-1.5 w-1.5 rounded-full bg-success" />
        </span>
        <Zap size={12} className="text-primary-glow" />
        GraphRAG online
      </div>
    </header>
  );
}
