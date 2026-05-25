"use client";

interface EmergencyBannerProps {
  show: boolean;
}

export default function EmergencyBanner({ show }: EmergencyBannerProps) {
  if (!show) return null;

  return (
    <div
      role="alert"
      className="w-full flex items-center justify-center gap-3 px-4 py-3 text-sm z-50 relative"
      style={{
        background: "#fee2e2",
        boxShadow: "0 4px 12px rgba(220, 38, 38, 0.15)",
      }}
    >
      <span className="font-bold text-red-700">Medical Emergency - Call 112 immediately</span>
    </div>
  );
}
