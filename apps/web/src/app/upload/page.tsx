"use client";

import { RedirectToSignIn, useAuth } from "@clerk/nextjs";
import { useState, useCallback, type ReactNode } from "react";
import Link from "next/link";
import ReactMarkdown from "react-markdown";
import { uploadReport, BloodValue, Citation } from "@/lib/api";
import DisclaimerBanner from "@/components/DisclaimerBanner";
import EmergencyBanner from "@/components/EmergencyBanner";
import RiskBadge from "@/components/RiskBadge";
import SourceCitation from "@/components/SourceCitation";

interface UploadResult {
  blood_values: BloodValue[];
  explanation: string;
  citations: Citation[];
  emergency: boolean;
  disclaimer: string;
  ocr_used: boolean;
  pdf_info: { page_count: number; file_size_kb: number };
}

function SignedIn({ children }: { children: ReactNode }) {
  const { isLoaded, isSignedIn } = useAuth();
  if (!isLoaded || !isSignedIn) return null;
  return <>{children}</>;
}

function SignedOut({ children }: { children: ReactNode }) {
  const { isLoaded, isSignedIn } = useAuth();
  if (!isLoaded || isSignedIn) return null;
  return <>{children}</>;
}

export default function UploadPage() {
  const [file, setFile] = useState<File | null>(null);
  const [dragging, setDragging] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<UploadResult | null>(null);

  const handleFile = (f: File) => {
    if (f.type !== "application/pdf") {
      setError("Only PDF files are allowed. Please select a .pdf file.");
      return;
    }
    setError(null);
    setFile(f);
    setResult(null);
  };

  const onDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setDragging(false);
    const f = e.dataTransfer.files[0];
    if (f) handleFile(f);
  }, []);

  const handleUpload = async () => {
    if (!file) return;
    setLoading(true);
    setError(null);
    try {
      const data = await uploadReport(file);
      setResult(data);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Upload failed. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const calcRisk = (values: BloodValue[]): "low" | "medium" | "high" => {
    const criticalCount = values.filter((v) => 
        v.status === "critical" || 
        v.status === "critical_low" || 
        v.status === "critical_high" ||
        v.status === "deficient"
    ).length;
    
    const abnormalCount = values.filter((v) =>
        v.status === "low" ||
        v.status === "high" ||
        v.status === "prediabetes"
    ).length;
    
    if (criticalCount > 0) return "high";
    if (abnormalCount >= 2) return "high";
    if (abnormalCount === 1) return "medium";
    return "low";
  };

  return (
    <>
      <SignedIn>
        <div className="min-h-screen bg-[var(--surface-alt)] font-sans flex flex-col">
      {/* â”€â”€ HEADER â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ */}
      <header className="flex items-center px-6 py-4 bg-white border-b border-[var(--border)] sticky top-0 z-20">
        <div className="max-w-[900px] w-full mx-auto flex items-center gap-4 relative">
          <Link href="/" className="text-sm font-semibold text-[var(--secondary)] hover:text-[var(--secondary-light)] transition-colors absolute left-0">
            &lt; Back
          </Link>
          <span className="font-bold text-lg text-[var(--primary)] mx-auto">
            Upload Lab Report
          </span>
        </div>
      </header>

      <EmergencyBanner show={result?.emergency || false} />

      <main className="flex-1 w-full max-w-[900px] mx-auto px-6 py-12">
        
        {/* â”€â”€ UPLOAD STATE â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ */}
        {!result && !loading && (
          <div className="max-w-lg mx-auto bg-white rounded-2xl shadow-lg border border-[var(--border)] overflow-hidden animate-fade-in">
            <div className="p-8">
              <div className="flex justify-center mb-4">
                <span className="px-3 py-1 bg-[var(--teal-bg)] text-[var(--secondary)] text-[10px] font-bold tracking-widest uppercase rounded-full">
                  AI Health Information â€” Not a Diagnosis
                </span>
              </div>
              <h2 className="text-2xl font-bold text-[var(--primary)] text-center mb-2">Upload Your Lab Report</h2>
              <p className="text-[var(--text-secondary)] text-sm text-center mb-8">
                Get a plain-language explanation of your blood test results in seconds.
              </p>

              <label
                htmlFor="file-input"
                className={`relative flex flex-col items-center justify-center w-full h-48 rounded-xl transition-all cursor-pointer border-2 border-dashed ${
                  dragging 
                    ? "border-[var(--secondary)] bg-[var(--teal-bg)]" 
                    : "border-[var(--secondary)]/30 hover:border-[var(--secondary)] hover:bg-[var(--teal-bg)]/50"
                }`}
                onDrop={onDrop}
                onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
                onDragLeave={() => setDragging(false)}
              >
                <input
                  id="file-input"
                  type="file"
                  accept="application/pdf"
                  className="hidden"
                  onChange={(e) => e.target.files?.[0] && handleFile(e.target.files[0])}
                />

                {file ? (
                  <div className="flex flex-col items-center gap-3 p-6 text-center">
                    <span className="text-4xl text-[var(--secondary)]">ðŸ“„</span>
                    <div>
                      <p className="font-bold text-sm text-[var(--primary)] truncate max-w-[250px]">{file.name}</p>
                      <p className="text-xs font-semibold text-[var(--text-muted)] mt-1">
                        {(file.size / 1024).toFixed(1)} KB
                      </p>
                    </div>
                  </div>
                ) : (
                  <div className="flex flex-col items-center gap-3 p-6 text-center">
                    <div className="w-12 h-12 rounded-full bg-[var(--teal-bg)] flex items-center justify-center text-[var(--secondary)] mb-2">
                      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                        <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
                        <polyline points="17 8 12 3 7 8" />
                        <line x1="12" y1="3" x2="12" y2="15" />
                      </svg>
                    </div>
                    <p className="font-bold text-[var(--primary)]">Drop your PDF here</p>
                    <p className="text-sm font-medium text-[var(--secondary)] underline decoration-2 underline-offset-4">or click to browse</p>
                  </div>
                )}
              </label>

              <div className="mt-4 flex items-center justify-center gap-1.5 text-xs text-[var(--text-muted)] font-medium">
                <span>ðŸ”’</span> Encrypted & Private. Never stored.
              </div>

              {error && (
                <div className="mt-6 px-4 py-3 rounded-xl bg-red-50 border border-red-100 text-red-600 text-sm font-semibold flex items-center justify-center gap-2">
                  <span>âš ï¸</span> {error}
                </div>
              )}

              <button
                onClick={handleUpload}
                disabled={!file}
                className="w-full mt-8 py-3.5 rounded-full font-bold text-white bg-[var(--secondary)] hover:bg-[var(--secondary-light)] transition-colors shadow-md disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
              >
                Analyze Report <span>â†’</span>
              </button>
            </div>
          </div>
        )}

        {/* â”€â”€ LOADING STATE â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ */}
        {loading && (
          <div className="flex flex-col items-center justify-center py-20 text-center animate-fade-in">
            <div className="w-16 h-16 border-4 border-[var(--teal-bg)] border-t-[var(--secondary)] rounded-full animate-spin mb-6"></div>
            <h2 className="font-bold text-2xl text-[var(--primary)] mb-2">Analyzing your report...</h2>
            <p className="text-[var(--text-secondary)] font-medium">Extracting clinical values and generating insights (15-20s)</p>
          </div>
        )}

        {/* â”€â”€ RESULTS STATE â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ */}
        {result && (
          <div className="flex flex-col gap-8 animate-slide-up">
            
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <h2 className="text-3xl font-bold text-[var(--primary)] tracking-tight">Educational Report Summary</h2>
                {result.ocr_used && (
                  <div className="px-3 py-1 rounded-full bg-[var(--teal-bg)] text-[var(--secondary)] text-xs font-semibold">
                    ðŸ” Scanned PDF detected â€” OCR was used
                  </div>
                )}
              </div>
              <button
                onClick={() => { setResult(null); setFile(null); }}
                className="text-sm font-semibold text-[var(--primary)] border border-[var(--border)] px-4 py-2 rounded-full hover:bg-white transition-colors bg-white shadow-sm"
              >
                Upload Another
              </button>
            </div>

            {/* Risk Banner */}
            <div className="bg-white rounded-xl shadow-sm border border-[var(--border)] p-4 flex items-center justify-between">
              <span className="font-bold text-[var(--text-secondary)] text-sm uppercase tracking-wide">Overall Risk Level</span>
              <RiskBadge level={calcRisk(result.blood_values)} />
            </div>

            <div className="rounded-xl border border-red-200 bg-red-50 p-4 mb-2 text-sm font-semibold leading-relaxed text-red-700">
              âš ï¸ This is NOT a medical diagnosis. These are educational
              explanations only. Please consult a qualified doctor before making
              any health decisions.
            </div>

            {/* Blood Values Table */}
            {result.blood_values.length > 0 && (
              <div className="bg-white rounded-xl shadow-sm border border-[var(--border)] overflow-hidden">
                <div className="px-6 py-4 border-b border-[var(--border)] bg-[var(--surface-alt)]">
                  <h3 className="font-bold text-[var(--primary)] flex items-center gap-2">
                    <span className="text-[var(--secondary)] text-lg">ðŸ©¸</span>
                    Key Biomarkers
                  </h3>
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full text-sm text-left">
                    <thead>
                      <tr className="bg-[var(--surface-alt)]/50 border-b border-[var(--border)]">
                        <th className="px-6 py-3 font-bold text-[10px] uppercase tracking-widest text-[var(--text-muted)]">Parameter</th>
                        <th className="px-6 py-3 font-bold text-[10px] uppercase tracking-widest text-[var(--text-muted)]">Value</th>
                        <th className="px-6 py-3 font-bold text-[10px] uppercase tracking-widest text-[var(--text-muted)]">Normal Range</th>
                        <th className="px-6 py-3 font-bold text-[10px] uppercase tracking-widest text-[var(--text-muted)]">Status</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-[var(--border)]">
                      {result.blood_values.map((v, i) => (
                        <tr key={i} className="hover:bg-[var(--surface-alt)]/50 transition-colors">
                          <td className="px-6 py-4 font-semibold text-[var(--primary)]">{v.name}</td>
                          <td className="px-6 py-4">
                            <span className="font-bold text-[var(--primary)] mr-1">{v.value}</span>
                            <span className="text-[var(--text-muted)] text-xs">{v.unit}</span>
                          </td>
                          <td className="px-6 py-4 text-[var(--text-secondary)]">{v.normal_range}</td>
                          <td className="px-6 py-4">
                            {v.status === 'normal' && (
                                <span className="px-2 py-1 bg-teal-50 text-teal-700 
                                                 border border-teal-200 text-xs font-bold rounded-md">
                                    Normal
                                </span>
                            )}
                            {v.status === 'low' && (
                                <span className="px-2 py-1 bg-amber-50 text-amber-700 
                                                 border border-amber-200 text-xs font-bold rounded-md">
                                    Low
                                </span>
                            )}
                            {v.status === 'high' && (
                                <span className="px-2 py-1 bg-red-50 text-red-700 
                                                 border border-red-200 text-xs font-bold rounded-md">
                                    High
                                </span>
                            )}
                            {v.status === 'critical_low' && (
                                <span className="px-2 py-1 bg-red-100 text-red-800 
                                                 border border-red-400 text-xs font-bold rounded-md">
                                    Critical Low
                                </span>
                            )}
                            {v.status === 'critical_high' && (
                                <span className="px-2 py-1 bg-red-100 text-red-800 
                                                 border border-red-400 text-xs font-bold rounded-md">
                                    Critical High
                                </span>
                            )}
                            {v.status === 'deficient' && (
                                <span className="px-2 py-1 bg-purple-50 text-purple-700 
                                                 border border-purple-300 text-xs font-bold rounded-md">
                                    Deficient
                                </span>
                            )}
                            {v.status === 'prediabetes' && (
                                <span className="px-2 py-1 bg-orange-50 text-orange-700 
                                                 border border-orange-300 text-xs font-bold rounded-md">
                                    Pre-Diabetes
                                </span>
                            )}
                            {v.status === 'qualitative' && (
                                <span className="px-2 py-1 bg-gray-50 text-gray-600 
                                                 border border-gray-200 text-xs font-bold rounded-md">
                                    See Report
                                </span>
                            )}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              
              {/* AI Explanation (2/3 width) */}
              <div className="md:col-span-2 flex flex-col gap-4">
                <div className="bg-white rounded-xl shadow-sm border border-[var(--border)] p-6">
                  <div className="flex items-center gap-2 mb-4 pb-4 border-b border-[var(--border)]">
                    <span className="text-xl">ðŸ¤–</span>
                    <h3 className="font-bold text-[var(--primary)]">AI Analysis</h3>
                  </div>
                  <ReactMarkdown className="prose prose-sm max-w-none text-[var(--text-secondary)]">
                    {result.explanation}
                  </ReactMarkdown>
                </div>
                
                <SourceCitation citations={result.citations} />
              </div>

              {/* Doctor Questions & Actions (1/3 width) */}
              <div className="flex flex-col gap-6">
                <div className="bg-[var(--teal-bg)] rounded-xl border border-[var(--secondary-light)] p-6">
                  <h3 className="font-bold text-[var(--primary)] flex items-center gap-2 mb-4 pb-3 border-b border-[var(--secondary-light)]/30">
                    <span>â“</span> Questions for Your Doctor
                  </h3>
                  <ol className="flex flex-col gap-3 text-sm font-medium text-[var(--text-primary)]">
                    {[
                      "Which of my values concern you most, and why?",
                      "Should I repeat this test, and when?",
                      "Are there lifestyle changes that could help improve my results?",
                      "Do I need any further tests or consultations?"
                    ].map((q, i) => (
                      <li key={i} className="flex gap-2">
                        <span className="font-bold text-[var(--secondary)]">{i + 1}.</span>
                        <span>{q}</span>
                      </li>
                    ))}
                  </ol>
                </div>

                <Link
                  href="/chat"
                  className="w-full py-4 rounded-full font-bold text-white bg-[var(--primary)] hover:bg-[var(--primary-light)] transition-colors shadow-md flex items-center justify-center gap-2"
                >
                  <span>ðŸ’¬</span> Ask Follow-up Questions
                </Link>
              </div>

            </div>

            <div className="mt-4">
              <DisclaimerBanner />
            </div>

          </div>
        )}

      </main>
        </div>
      </SignedIn>
      <SignedOut>
        <RedirectToSignIn />
      </SignedOut>
    </>
  );
}
