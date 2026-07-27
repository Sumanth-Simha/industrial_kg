import { Activity, AlertTriangle, ClipboardList, Cpu, TrendingUp } from "lucide-react";

const SUGGESTIONS = [
  { icon: AlertTriangle, text: "Which machines are at high risk?" },
  { icon: Cpu, text: "Explain bearing failure." },
  { icon: ClipboardList, text: "Show maintenance history." },
  { icon: Activity, text: "List faulty components." },
  { icon: TrendingUp, text: "Predict next failure." },
];

export function SuggestionCards({ onPick }: { onPick: (q: string) => void }) {
  return (
    <div className="grid gap-3 md:grid-cols-2 lg:grid-cols-3 w-full max-w-3xl">
      {SUGGESTIONS.map((s, i) => (
        <button
          key={s.text}
          onClick={() => onPick(s.text)}
          className="group text-left glass rounded-xl p-4 hover:border-primary/40 hover:bg-surface-2/70 transition animate-fade-up"
          style={{ animationDelay: `${i * 60}ms` }}
        >
          <div className="flex items-start gap-3">
            <div className="h-8 w-8 rounded-lg bg-primary/15 text-primary-glow inline-flex items-center justify-center shrink-0">
              <s.icon size={16} />
            </div>
            <div className="text-sm text-foreground/90 group-hover:text-foreground">
              {s.text}
            </div>
          </div>
        </button>
      ))}
    </div>
  );
}
