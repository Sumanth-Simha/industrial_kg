export function reportRuntimeError(error: unknown, context: Record<string, unknown> = {}) {
  if (typeof window === "undefined") {
    console.error(error, context);
    return;
  }

  console.error(error, context);
  window.dispatchEvent(
    new CustomEvent("app:runtime-error", {
      detail: { error, context },
    }),
  );
}
