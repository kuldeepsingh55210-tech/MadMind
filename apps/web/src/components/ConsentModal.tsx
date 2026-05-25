"use client";

import { useEffect, useState } from "react";

const CONSENT_KEY = "medmind_consent_v1";

const consentPoints = [
  "MedMind provides EDUCATIONAL information only",
  "This is NOT a medical diagnosis tool",
  "Do NOT make medical decisions based on this app",
  "Always consult a qualified doctor",
  "Your queries are processed by AI, not doctors",
];

function WarningIcon() {
  return (
    <svg
      aria-hidden="true"
      className="h-7 w-7"
      fill="none"
      viewBox="0 0 24 24"
      stroke="currentColor"
      strokeWidth={2}
    >
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        d="M12 9v4m0 4h.01M10.29 3.86 1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0Z"
      />
    </svg>
  );
}

function ShieldIcon() {
  return (
    <svg
      aria-hidden="true"
      className="h-4 w-4"
      fill="none"
      viewBox="0 0 24 24"
      stroke="currentColor"
      strokeWidth={2}
    >
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        d="M12 3 5 6v5c0 4.42 2.91 8.36 7 9.62 4.09-1.26 7-5.2 7-9.62V6l-7-3Z"
      />
      <path strokeLinecap="round" strokeLinejoin="round" d="m9 12 2 2 4-4" />
    </svg>
  );
}

export default function ConsentModal() {
  const [show, setShow] = useState(false);

  useEffect(() => {
    const given = localStorage.getItem(CONSENT_KEY);
    // First-visit check must read browser storage after hydration.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    if (!given) setShow(true);
  }, []);

  if (!show) return null;

  const acceptConsent = () => {
    localStorage.setItem(CONSENT_KEY, "true");
    setShow(false);
  };

  const exitApp = () => {
    window.location.href = "https://www.google.com";
  };

  return (
    <div
      aria-labelledby="consent-modal-title"
      aria-modal="true"
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 px-4 py-6"
      role="dialog"
    >
      <div className="w-full max-w-md rounded-2xl bg-white p-6 shadow-xl">
        <div className="mb-5 flex flex-col items-center text-center">
          <div className="mb-4 flex h-14 w-14 items-center justify-center rounded-full bg-amber-100 text-amber-600">
            <WarningIcon />
          </div>
          <h2
            id="consent-modal-title"
            className="text-2xl font-bold leading-tight text-[#0a1628]"
          >
            Before You Continue
          </h2>
          <p className="mt-2 text-sm font-medium text-gray-500">
            Please read carefully
          </p>
        </div>

        <ul className="space-y-3">
          {consentPoints.map((point) => (
            <li key={point} className="flex gap-3 text-sm font-medium text-gray-700">
              <span className="mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-[#00b8a9]/10 text-[#00b8a9]">
                <ShieldIcon />
              </span>
              <span>{point}</span>
            </li>
          ))}
        </ul>

        <div className="mt-6 rounded-xl border border-red-100 bg-red-50 p-4 text-sm font-semibold leading-relaxed text-red-700">
          MedMind is not a licensed medical service and is not regulated by CDSCO
          or any medical authority.
        </div>

        <div className="mt-6 space-y-3">
          <button
            className="w-full rounded-full bg-[#00b8a9] px-5 py-3 text-sm font-bold text-white shadow-sm transition-colors hover:bg-[#009f93] focus:outline-none focus:ring-2 focus:ring-[#00b8a9] focus:ring-offset-2"
            onClick={acceptConsent}
            type="button"
          >
            I Understand — Continue
          </button>
          <button
            className="w-full rounded-full border border-gray-300 bg-white px-5 py-3 text-sm font-bold text-gray-700 transition-colors hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-gray-300 focus:ring-offset-2"
            onClick={exitApp}
            type="button"
          >
            Exit App
          </button>
        </div>
      </div>
    </div>
  );
}
