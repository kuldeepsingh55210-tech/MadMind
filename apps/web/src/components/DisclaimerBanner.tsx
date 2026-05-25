export default function DisclaimerBanner() {
  return (
    <div
      className="w-full flex items-center justify-center gap-2 px-4 py-3 text-xs text-center border-t border-[var(--secondary-light)]"
      style={{
        background: "var(--teal-bg)",
        color: "var(--secondary)",
      }}
    >
      <span className="font-medium">
        Educational only - Always consult a qualified doctor
      </span>
    </div>
  );
}
