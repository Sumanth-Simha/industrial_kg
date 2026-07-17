import { cn } from "@/lib/utils";

export function Logo({ className, size = 32 }: { className?: string; size?: number }) {
  return (
    <div className={cn("relative inline-flex items-center justify-center", className)} style={{ width: size, height: size }}>
      <div
        className="absolute inset-0 rounded-xl bg-gradient-to-br from-primary to-primary-glow"
        style={{ filter: "blur(10px)", opacity: 0.55 }}
      />
      <svg viewBox="0 0 32 32" width={size} height={size} className="relative">
        <defs>
          <linearGradient id="lgLogo" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stopColor="oklch(0.82 0.14 230)" />
            <stop offset="100%" stopColor="oklch(0.60 0.19 250)" />
          </linearGradient>
        </defs>
        <rect x="1" y="1" width="30" height="30" rx="8" fill="url(#lgLogo)" />
        <g stroke="oklch(0.10 0.02 250)" strokeWidth="1.6" strokeLinecap="round">
          <circle cx="10" cy="10" r="2" fill="oklch(0.10 0.02 250)" />
          <circle cx="22" cy="10" r="2" fill="oklch(0.10 0.02 250)" />
          <circle cx="16" cy="20" r="2" fill="oklch(0.10 0.02 250)" />
          <circle cx="10" cy="24" r="1.6" fill="oklch(0.10 0.02 250)" />
          <circle cx="22" cy="24" r="1.6" fill="oklch(0.10 0.02 250)" />
          <line x1="10" y1="10" x2="16" y2="20" />
          <line x1="22" y1="10" x2="16" y2="20" />
          <line x1="10" y1="10" x2="22" y2="10" />
          <line x1="16" y1="20" x2="10" y2="24" />
          <line x1="16" y1="20" x2="22" y2="24" />
        </g>
      </svg>
    </div>
  );
}

export function BrandMark({ compact = false }: { compact?: boolean }) {
  return (
    <div className="flex items-center gap-2.5">
      <Logo size={compact ? 28 : 32} />
      <div className="leading-tight">
        <div className="font-display font-semibold text-[15px] tracking-tight">Industrial KG</div>
        {!compact && <div className="text-[11px] text-muted-foreground -mt-0.5">Predictive Maintenance AI</div>}
      </div>
    </div>
  );
}
