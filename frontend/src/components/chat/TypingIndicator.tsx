export function TypingIndicator() {
  return (
    <div className="inline-flex items-center gap-1.5 px-1 py-2">
      {[0, 1, 2].map((i) => (
        <span
          key={i}
          className="h-1.5 w-1.5 rounded-full bg-primary-glow"
          style={{ animation: `blink 1.4s ease-in-out ${i * 0.15}s infinite` }}
        />
      ))}
    </div>
  );
}
