import { createFileRoute, Link, useNavigate } from "@tanstack/react-router";
import { useMemo, useState } from "react";
import { Mail, Lock, User, ArrowRight } from "lucide-react";
import { BrandMark } from "@/components/brand/Logo";
import { Field } from "@/components/ui/Field";
import { Spinner } from "@/components/ui/Spinner";
import { upsertLoggedInProfile } from "@/lib/app-storage";
import {
  validateConfirmPassword,
  validateFullName,
  validateGmail,
  validateSignupPassword,
} from "@/utils/validators";

export const Route = createFileRoute("/signup")({
  component: SignupPage,
});

function SignupPage() {
  const navigate = useNavigate();
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [touched, setTouched] = useState<Record<string, boolean>>({});
  const [submitting, setSubmitting] = useState(false);

  const nameV = useMemo(() => validateFullName(name), [name]);
  const emailV = useMemo(() => validateGmail(email), [email]);
  const pwV = useMemo(() => validateSignupPassword(password), [password]);
  const confirmV = useMemo(() => validateConfirmPassword(password, confirm), [password, confirm]);

  const canSubmit = nameV.valid && emailV.valid && pwV.valid && confirmV.valid && !submitting;

  const state = (v: { valid: boolean }, t?: boolean) =>
    (!t ? "idle" : v.valid ? "valid" : "invalid") as "idle" | "valid" | "invalid";

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!canSubmit) return;
    setSubmitting(true);
    await new Promise((r) => setTimeout(r, 600));
    upsertLoggedInProfile({ email, fullName: name, signInMethod: "Email" });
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
          <h1 className="font-display text-2xl font-semibold text-center">Create your account</h1>
          <p className="mt-1 text-sm text-center text-muted-foreground">
            Start exploring your industrial knowledge graph
          </p>

          <form onSubmit={onSubmit} className="mt-7 space-y-3.5">
            <Field
              label="Full name"
              name="name"
              placeholder="Ada Lovelace"
              icon={<User size={16} />}
              value={name}
              onChange={(e) => setName(e.target.value)}
              onBlur={() => setTouched((t) => ({ ...t, name: true }))}
              state={state(nameV, touched.name || name.length > 0)}
              error={touched.name || name.length > 0 ? nameV.message : undefined}
              autoComplete="name"
            />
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
              placeholder="Password@123"
              icon={<Lock size={16} />}
              isPassword
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              onBlur={() => setTouched((t) => ({ ...t, password: true }))}
              state={state(pwV, touched.password || password.length > 0)}
              error={touched.password || password.length > 0 ? pwV.message : undefined}
              autoComplete="new-password"
            />
            <Field
              label="Confirm password"
              name="confirm"
              placeholder="Re-enter password"
              icon={<Lock size={16} />}
              isPassword
              value={confirm}
              onChange={(e) => setConfirm(e.target.value)}
              onBlur={() => setTouched((t) => ({ ...t, confirm: true }))}
              state={state(confirmV, touched.confirm || confirm.length > 0)}
              error={touched.confirm || confirm.length > 0 ? confirmV.message : undefined}
              autoComplete="new-password"
            />

            <button
              type="submit"
              disabled={!canSubmit}
              className="mt-2 w-full inline-flex items-center justify-center gap-2 rounded-lg bg-primary text-primary-foreground font-medium h-11 disabled:opacity-40 disabled:cursor-not-allowed hover:brightness-110 transition"
            >
              {submitting ? (
                <Spinner />
              ) : (
                <>
                  Create account <ArrowRight size={16} />
                </>
              )}
            </button>
          </form>

          <div className="mt-6 text-center text-sm text-muted-foreground">
            Already have an account?{" "}
            <Link to="/login" className="text-primary-glow hover:underline">
              Login
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
