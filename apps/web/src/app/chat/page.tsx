"use client";

import { RedirectToSignIn, useAuth } from "@clerk/nextjs";
import { useState, useRef, useEffect, type ReactNode } from "react";
import Link from "next/link";
import ReactMarkdown from "react-markdown";
import { streamChat, Citation, HistoryMessage } from "@/lib/api";
import EmergencyBanner from "@/components/EmergencyBanner";
import SourceCitation from "@/components/SourceCitation";

interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  citations?: Citation[];
  isStreaming?: boolean;
  confidence?: string;
}

const SUGGESTIONS = [
  "What does low hemoglobin mean?",
  "Explain my blood sugar levels",
  "What questions should I ask my doctor?",
  "Meri report samjhao",
];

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

const createMessageId = (prefix: string) => `${prefix}-${Date.now()}`;

export default function ChatPage() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [language, setLanguage] = useState<"en" | "hi">("en");
  const [loading, setLoading] = useState(false);
  const [emergency, setEmergency] = useState(false);
  const [convId, setConvId] = useState<string | null>(null);
  const bottomRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const getHistory = (): HistoryMessage[] =>
    messages
      .filter((m) => !m.isStreaming)
      .slice(-10)
      .map((m) => ({ role: m.role, content: m.content }));

  const handleSend = async (overrideQuery?: string) => {
    const query = (overrideQuery ?? input).trim();
    if (!query || loading) return;

    const userMsg: Message = { id: createMessageId("u"), role: "user", content: query };
    const assistantId = createMessageId("a");
    const assistantMsg: Message = { id: assistantId, role: "assistant", content: "", isStreaming: true };

    setMessages((prev) => [...prev, userMsg, assistantMsg]);
    setInput("");
    setLoading(true);
    setEmergency(false);

    try {
      const history = getHistory();
      let fullContent = "";

      for await (const event of streamChat(query, language, history, undefined, convId)) {
        if (event.type === "error") {
          setMessages((prev) =>
            prev.map((m) =>
              m.id === assistantId
                ? { ...m, content: event.message, isStreaming: false }
                : m
            )
          );
          break;
        } else if (event.type === "conversation_id" && event.conversation_id) {
          setConvId(event.conversation_id);
        } else if (event.type === "token" && event.content) {
          fullContent += event.content;
          setMessages((prev) =>
            prev.map((m) => (m.id === assistantId ? { ...m, content: fullContent } : m))
          );
        } else if (event.type === "citations") {
          setMessages((prev) =>
            prev.map((m) => (m.id === assistantId ? { ...m, citations: event.citations } : m))
          );
        } else if (event.type === "confidence") {
          setMessages((prev) =>
            prev.map((m) => (m.id === assistantId ? { ...m, confidence: event.confidence } : m))
          );
        } else if (event.type === "done") {
          if (event.emergency) setEmergency(true);
          setMessages((prev) =>
            prev.map((m) => (m.id === assistantId ? { ...m, isStreaming: false } : m))
          );
        }
      }
    } catch (error) {
      console.error("Stream error:", error);
      setMessages((prev) =>
        prev.map((m) =>
          m.id === assistantId
            ? { ...m, content: "Sorry, something went wrong. Please try again.", isStreaming: false }
            : m
        )
      );
    } finally {
      // Always stop loading state
      setLoading(false);
      // Always stop streaming on last message
      setMessages((prev) =>
        prev.map((m, i) =>
          i === prev.length - 1 ? { ...m, isStreaming: false } : m
        )
      );
      inputRef.current?.focus();
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <>
      <SignedIn>
        <div className="flex flex-col h-screen bg-[var(--surface-alt)] font-sans">
      <div className="max-w-[800px] w-full mx-auto flex flex-col h-full bg-[var(--surface-alt)] shadow-2xl shadow-[var(--primary)]/5 relative">

        {/* â”€â”€ HEADER â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ */}
        <header className="flex items-center justify-between px-6 py-4 bg-white border-b border-[var(--border)] sticky top-0 z-20">
          <Link href="/" className="text-sm font-semibold text-[var(--secondary)] hover:text-[var(--secondary-light)] transition-colors">
            &lt; Back to Home
          </Link>

          <span className="font-bold text-lg text-[var(--primary)] absolute left-1/2 -translate-x-1/2">
            MedMind AI Chat
          </span>

          <div className="flex items-center gap-4">
            <div className="flex items-center p-1 rounded-full bg-[var(--surface-alt)] border border-[var(--border)]">
              {(["en", "hi"] as const).map((lang) => (
                <button
                  key={lang}
                  onClick={() => setLanguage(lang)}
                  className={`px-3 py-1 rounded-full text-xs font-bold transition-all ${
                    language === lang 
                      ? "bg-[var(--secondary)] text-white shadow-sm" 
                      : "text-[var(--text-muted)] hover:text-[var(--primary)]"
                  }`}
                >
                  {lang === "en" ? "English" : "Hinglish"}
                </button>
              ))}
            </div>
            <button
              onClick={() => { setConvId(null); setMessages([]); }}
              className="text-sm font-semibold px-4 py-1.5 rounded-full border border-[var(--border)] text-[var(--primary)] hover:bg-[var(--surface-alt)] transition-colors"
            >
              New Chat
            </button>
          </div>
        </header>

        {/* DISCLAIMER BAR */}
        <div className="w-full bg-[var(--teal-bg)] text-[var(--secondary)] text-xs font-semibold text-center py-2 border-b border-[var(--secondary-light)]">
          Educational only - Always consult a qualified doctor
        </div>

        <EmergencyBanner show={emergency} />

        {/* â”€â”€ MESSAGES â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ */}
        <div className="flex-1 overflow-y-auto px-6 py-8 custom-scrollbar">
          <div className="flex flex-col gap-6">

            {/* Welcome State */}
            {messages.length === 0 && (
              <div className="flex flex-col items-center justify-center text-center mt-12 mb-8 animate-fade-in">
                
                <h2 className="text-3xl font-bold text-[var(--primary)] mb-2 tracking-tight">
                  MedMind AI
                </h2>
                <p className="text-[var(--text-secondary)] font-medium mb-10">
                  Samjho Apni Health Report
                </p>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 w-full max-w-md">
                  {SUGGESTIONS.map((s) => (
                    <button
                      key={s}
                      onClick={() => handleSend(s)}
                      className="px-4 py-3 rounded-xl border border-[var(--secondary)] text-[var(--secondary)] font-medium text-sm hover:bg-[var(--secondary)] hover:text-white transition-colors text-left"
                    >
                      {s}
                    </button>
                  ))}
                </div>
              </div>
            )}

                        {/* Message List */}
            {messages.map((msg) => (
              <div key={msg.id} className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"} animate-slide-up`}>
                <div className={`flex flex-col ${msg.role === "assistant" ? "items-start" : "items-end"}`}>
                  <div 
                    className={`max-w-[85%] px-5 py-4 ${
                      msg.role === "user" 
                        ? "bg-[var(--primary)] text-white rounded-2xl rounded-br-sm shadow-md" 
                        : "bg-white text-[var(--text-primary)] rounded-2xl rounded-bl-sm border border-[var(--border)] shadow-sm"
                    }`}
                  >
                    {msg.role === "assistant" && (
                      <div className="flex items-center gap-2 mb-3">
                        <span className="text-[10px] font-bold tracking-widest text-[var(--secondary)] uppercase">MedMind AI</span>
                      </div>
                    )}

                    {msg.isStreaming && !msg.content ? (
                      <div className="flex items-center gap-1.5 py-1">
                        <span className="typing-dot" />
                        <span className="typing-dot" />
                        <span className="typing-dot" />
                      </div>
                    ) : msg.role === "assistant" ? (
                      <ReactMarkdown className="prose prose-sm max-w-none text-[var(--text-primary)]">
                        {msg.content}
                      </ReactMarkdown>
                    ) : (
                      <p className="text-sm font-medium leading-relaxed">{msg.content}</p>
                    )}

                    {msg.citations && msg.citations.length > 0 && (
                      <SourceCitation citations={msg.citations} />
                    )}
                  </div>

                  {msg.role === "assistant" && msg.confidence && (
                    <div
                      className={`mt-2 px-3 py-1 rounded-full text-[11px] font-semibold ${
                        msg.confidence === "high"
                          ? "bg-green-50 text-green-700 border border-green-200"
                          : msg.confidence === "medium"
                            ? "bg-amber-50 text-amber-700 border border-amber-200"
                            : "bg-red-50 text-red-700 border border-red-200"
                      }`}
                    >
                      {msg.confidence === "high"
                        ? "High Confidence"
                        : msg.confidence === "medium"
                          ? "~ Verified Information"
                          : "Limited Info - Verify with Doctor"}
                    </div>
                  )}
                </div>
              </div>
            ))}

            {/* Loading State */}
            {loading && messages[messages.length - 1]?.role === "user" && (
              <div className="flex justify-start animate-fade-in">
                <div className="max-w-[85%] px-5 py-4 bg-white text-[var(--text-primary)] rounded-2xl rounded-bl-sm border border-[var(--border)] shadow-sm">
                  <div className="flex items-center gap-2 mb-3">
                    <span className="text-[10px] font-bold tracking-widest text-[var(--secondary)] uppercase">MedMind AI</span>
                  </div>
                  <div className="flex items-center gap-1.5 py-1">
                    <span className="typing-dot" />
                    <span className="typing-dot" />
                    <span className="typing-dot" />
                  </div>
                </div>
              </div>
            )}

            <div ref={bottomRef} className="h-2" />
          </div>
        </div>

        {/* â”€â”€ INPUT AREA â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ */}
        <div className="bg-white border-t border-[var(--border)] p-4 shadow-[0_-4px_20px_rgba(0,0,0,0.02)]">
          <div className="relative flex items-end gap-3 bg-[var(--surface-alt)] rounded-full pl-6 pr-2 py-2 border border-[var(--border)] focus-within:border-[var(--secondary)] focus-within:ring-2 focus-within:ring-[var(--teal-bg)] transition-all">
            <textarea
              ref={inputRef}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey) {
                  e.preventDefault();
                  handleSend();
                }
              }}
              disabled={loading}
              placeholder={language === "hi" ? "Apna sawal poochein..." : "Ask about your health or symptoms..."}
              className="flex-1 text-sm py-2.5 outline-none resize-none max-h-32 bg-transparent text-[var(--text-primary)] font-medium disabled:opacity-50"
              rows={1}
            />
            <button
              onClick={() => handleSend()}
              disabled={loading || !input.trim()}
              className="w-10 h-10 rounded-full bg-[var(--secondary)] text-white flex items-center justify-center hover:bg-[var(--secondary-light)] transition-colors shadow-md disabled:opacity-50 disabled:hover:bg-[var(--secondary)] shrink-0"
              title="Send message"
            >
              {loading ? (
                <span className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></span>
              ) : (
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                  <line x1="22" y1="2" x2="11" y2="13" />
                  <polygon points="22 2 15 22 11 13 2 9 22 2" />
                </svg>
              )}
            </button>
          </div>
        </div>

      </div>
        </div>
      </SignedIn>
      <SignedOut>
        <RedirectToSignIn />
      </SignedOut>
    </>
  );
}




