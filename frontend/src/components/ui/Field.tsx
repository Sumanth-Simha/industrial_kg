import { forwardRef, useState, type InputHTMLAttributes, type ReactNode } from "react";
import { Eye, EyeOff, AlertCircle, Check } from "lucide-react";
import { cn } from "@/lib/utils";

type State = "idle" | "valid" | "invalid";

interface FieldProps extends InputHTMLAttributes<HTMLInputElement> {
  label: string;
  icon?: ReactNode;
  error?: string;
  state?: State;
  isPassword?: boolean;
}

export const Field = forwardRef<HTMLInputElement, FieldProps>(function Field(
  { label, icon, error, state = "idle", isPassword, className, id, ...rest },
  ref,
) {
  const [show, setShow] = useState(false);
  const inputId = id || rest.name;
  const type = isPassword ? (show ? "text" : "password") : rest.type;

  const border =
    state === "invalid"
      ? "border-destructive/70 focus-within:border-destructive"
      : state === "valid"
        ? "border-success/60 focus-within:border-success"
        : "border-border focus-within:border-primary/70";

  return (
    <div className="space-y-1.5">
      <label htmlFor={inputId} className="text-xs font-medium text-muted-foreground">
        {label}
      </label>
      <div
        className={cn(
          "group flex items-center gap-2 rounded-lg border bg-input/60 px-3 h-11 transition-colors",
          border,
          className,
        )}
      >
        {icon && <span className="text-muted-foreground shrink-0">{icon}</span>}
        <input
          ref={ref}
          id={inputId}
          {...rest}
          type={type}
          className="flex-1 bg-transparent outline-none text-sm placeholder:text-muted-foreground/60"
        />
        {isPassword && (
          <button
            type="button"
            onClick={() => setShow((s) => !s)}
            className="text-muted-foreground hover:text-foreground transition"
            aria-label={show ? "Hide password" : "Show password"}
          >
            {show ? <EyeOff size={16} /> : <Eye size={16} />}
          </button>
        )}
        {state === "valid" && !isPassword && <Check size={16} className="text-success" />}
      </div>
      {error && (
        <p className="flex items-center gap-1.5 text-[11px] text-destructive">
          <AlertCircle size={12} /> {error}
        </p>
      )}
    </div>
  );
});
