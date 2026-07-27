import { createFileRoute, Link } from "@tanstack/react-router";
import { ArrowRight, Cpu, Network, ShieldCheck, Sparkles } from "lucide-react";
import { BrandMark } from "@/components/brand/Logo";

export const Route = createFileRoute("/")({
  component: Landing,
});

function Landing() {
  return (
    <div className="relative min-h-screen overflow-hidden">
      <div className="absolute inset-0 grid-bg opacity-40 pointer-events-none" />
      <div className="absolute -top-40 left-1/2 -translate-x-1/2 h-[600px] w-[900px] rounded-full bg-primary/20 blur-[120px] pointer-events-none" />

      <header className="relative z-10 flex items-center justify-between px-6 md:px-10 py-5">
        <BrandMark />
        <nav className="flex items-center gap-3">
          <Link to="/login" className="text-sm text-muted-foreground hover:text-foreground transition">
            Login
          </Link>
          <Link
            to="/signup"
            className="text-sm rounded-lg bg-primary/10 border border-primary/30 text-primary-glow hover:bg-primary/20 transition px-3.5 py-2"
          >
            Create account
          </Link>
        </nav>
      </header>

      <main className="relative z-10 mx-auto max-w-6xl px-6 pt-16 md:pt-24 pb-24">
        <div className="mx-auto max-w-3xl text-center animate-fade-up">
          <div className="mx-auto inline-flex items-center gap-2 rounded-full glass px-3 py-1.5 text-xs text-muted-foreground">
            <Sparkles size={12} className="text-primary-glow" />
            Powered by GraphRAG · Neo4j · FastAPI
          </div>

          <h1 className="mt-6 font-display text-5xl md:text-7xl font-semibold tracking-tight leading-[1.05]">
            Industrial Knowledge
            <br />
            <span className="bg-gradient-to-r from-primary-glow via-primary to-primary-glow bg-clip-text text-transparent">
              Graph Assistant
            </span>
          </h1>

          <p className="mt-6 text-base md:text-lg text-muted-foreground max-w-2xl mx-auto">
            AI-powered Predictive Maintenance using Knowledge Graphs and GraphRAG. Ask natural questions about machines, failures, sensors and SOPs — get answers grounded in your industrial data.
          </p>

          <div className="mt-9 flex items-center justify-center gap-3 flex-wrap">
            <Link
              to="/signup"
              className="group inline-flex items-center gap-2 rounded-xl bg-primary text-primary-foreground font-medium px-5 py-3 glow-primary hover:brightness-110 transition"
            >
              Get Started
              <ArrowRight size={16} className="group-hover:translate-x-0.5 transition" />
            </Link>
            <Link
              to="/login"
              className="inline-flex items-center gap-2 rounded-xl border border-border glass px-5 py-3 text-sm font-medium hover:bg-surface-2 transition"
            >
              Login
            </Link>
          </div>
        </div>

        <div className="mt-20 grid gap-4 md:grid-cols-3">
          {[
            { icon: Network, title: "Knowledge Graph", desc: "Neo4j-backed relationships across machines, parts, faults and sensors." },
            { icon: Cpu, title: "Predictive Insights", desc: "Anticipate failures before they cascade with graph-aware reasoning." },
            { icon: ShieldCheck, title: "SOP-Grounded", desc: "Every answer traces back to your manuals, records and maintenance history." },
          ].map((f, i) => (
            <div
              key={f.title}
              className="glass rounded-2xl p-5 animate-fade-up"
              style={{ animationDelay: `${100 + i * 80}ms` }}
            >
              <div className="inline-flex h-10 w-10 items-center justify-center rounded-xl bg-primary/15 text-primary-glow">
                <f.icon size={18} />
              </div>
              <h3 className="mt-4 font-semibold">{f.title}</h3>
              <p className="mt-1.5 text-sm text-muted-foreground">{f.desc}</p>
            </div>
          ))}
        </div>

        <div className="mt-16 glass rounded-2xl p-6 md:p-8">
          <div className="text-xs uppercase tracking-wider text-muted-foreground">Try asking</div>
          <div className="mt-4 grid gap-2 md:grid-cols-2 text-sm">
            {[
              "Why did Machine M102 fail?",
              "Which machine is likely to fail next?",
              "Show maintenance history of Machine A.",
              "Explain fault code F203.",
            ].map((q) => (
              <div key={q} className="rounded-lg border border-border bg-surface/40 px-4 py-3 font-mono text-[13px] text-muted-foreground">
                <span className="text-primary-glow">›</span> {q}
              </div>
            ))}
          </div>
        </div>
      </main>

      <footer className="relative z-10 border-t border-border/60 py-6 text-center text-xs text-muted-foreground">
        © {new Date().getFullYear()} Industrial KG Assistant · Built for engineers, by engineers.
      </footer>
    </div>
  );
}
