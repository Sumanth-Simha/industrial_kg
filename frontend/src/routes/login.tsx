import { createFileRoute, Link, useNavigate } from "@tanstack/react-router";
import { useMemo, useState } from "react";
import { Mail, Lock, ArrowRight } from "lucide-react";
import { BrandMark } from "@/components/brand/Logo";
import { Field } from "@/components/ui/Field";
import { Spinner } from "@/components/ui/Spinner";
import { upsertLoggedInProfile } from "@/lib/app-storage";
import { validateGmail, validateLoginPassword } from "@/utils/validators";

export const Route = createFileRoute("/login")({
  component: LoginPage,
});

function LoginPage() {
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [remember, setRemember] = useState(true);
  const [touched, setTouched] = useState<{ email?: boolean; password?: boolean }>({});
  const [submitting, setSubmitting] = useState(false);

  const emailV = useMemo(() => validateGmail(email), [email]);
  const pwV = useMemo(() => validateLoginPassword(password), [password]);
  const canSubmit = emailV.valid && pwV.valid && !submitting;

  const state = (v: { valid: boolean }, t?: boolean) =>
    (!t ? "idle" : v.valid ? "valid" : "invalid") as "idle" | "valid" | "invalid";

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!canSubmit) return;
    setSubmitting(true);
    await new Promise((r) => setTimeout(r, 600));
    upsertLoggedInProfile({ email, signInMethod: "Email" });
    navigate({ to: "/chat" });
  }

  return (
    <div className="relative min-h-screen flex items-center justify-center px-4 py-10">
      <div className="absolute inset-0 grid-bg opacity-30 pointer-events-none" />
      <div className="absolute -top-40 left-1/2 -translate-x-1/2 h-[500px] w-[800px] rounded-full bg-primary/20 blur-[120px] pointer-events-none" />

      <div className="relative w-full max-w-md animate-fade-up">
        <div className="flex justify-center mb-6">
          <Link to="/">
            <BrandMark />
          </Link>
        </div>

        <div className="glass rounded-2xl p-7 shadow-2xl shadow-black/40">
          <h1 className="font-display text-2xl font-semibold text-center">Welcome back</h1>
          <p className="mt-1 text-sm text-center text-muted-foreground">
            Sign in to continue to your workspace
          </p>

          <form onSubmit={onSubmit} className="mt-7 space-y-4">
            <Field
              label="Email"
              name="email"
              type="email"
              placeholder="you@gmail.com"
              icon={<Mail size={16} />}
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              onBlur={() => setTouched((t) => ({ ...t, email: true }))}
              state={state(emailV, touched.email || email.length > 0)}
              error={touched.email || email.length > 0 ? emailV.message : undefined}
              autoComplete="email"
            />
            <Field
              label="Password"
              name="password"
              placeholder="Enter your password"
              icon={<Lock size={16} />}
              isPassword
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              onBlur={() => setTouched((t) => ({ ...t, password: true }))}
              state={state(pwV, touched.password || password.length > 0)}
              error={touched.password || password.length > 0 ? pwV.message : undefined}
              autoComplete="current-password"
            />

            <div className="flex items-center justify-between text-xs">
              <label className="flex items-center gap-2 cursor-pointer select-none text-muted-foreground">
                <input
                  type="checkbox"
                  checked={remember}
                  onChange={(e) => setRemember(e.target.checked)}
                  className="h-4 w-4 rounded border-border bg-input accent-[oklch(0.68_0.17_240)]"
                />
                Remember me
              </label>
              <button type="button" className="text-primary-glow hover:underline">
                Forgot password?
              </button>
            </div>

            <button
              type="submit"
              disabled={!canSubmit}
              className="w-full inline-flex items-center justify-center gap-2 rounded-lg bg-primary text-primary-foreground font-medium h-11 disabled:opacity-40 disabled:cursor-not-allowed hover:brightness-110 transition"
            >
              {submitting ? (
                <Spinner />
              ) : (
                <>
                  Login <ArrowRight size={16} />
                </>
              )}
            </button>
          </form>

          <div className="mt-6 text-center text-sm text-muted-foreground">
            Don't have an account?{" "}
            <Link to="/signup" className="text-primary-glow hover:underline">
              Sign up
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
