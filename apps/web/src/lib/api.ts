/**
 * api.ts — MedMind frontend API client
 * Handles SSE streaming for chat and multipart upload for reports.
 */

const API_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

// ---------------------------------------------------------------------------
// Types
// ---------------------------------------------------------------------------
export interface Citation {
  source_name: string;
  source_url: string;
  chunk_text: string;
  relevance_score: number;
}

export type SSEEvent =
  | { type: "token"; content: string }
  | { type: "citations"; citations: Citation[] }
  | { type: "done"; emergency?: boolean }
  | { type: "conversation_id"; conversation_id: string }
  | { type: "confidence"; confidence: string }
  | { type: "error"; message: string };

export interface UploadResult {
  blood_values: BloodValue[];
  explanation: string;
  citations: Citation[];
  emergency: boolean;
  disclaimer: string;
  ocr_used: boolean;
  pdf_info: { page_count: number; file_size_kb: number };
  text_length: number;
}

export interface BloodValue {
  name: string;
  value: number;
  unit: string;
  normal_range: string;
  status: "normal" | "low" | "high" | "critical" | 
        "critical_low" | "critical_high" | 
        "deficient" | "prediabetes" | "qualitative";
  explanation: string;
}

export interface HistoryMessage {
  role: "user" | "assistant";
  content: string;
}

// ---------------------------------------------------------------------------
// Chat — SSE streaming
// ---------------------------------------------------------------------------
export async function* streamChat(
  query: string,
  language: string,
  history: HistoryMessage[],
  reportContext?: string,
  conversationId?: string | null
): AsyncGenerator<SSEEvent> {
  const response = await fetch(`${API_URL}/api/v1/chat/message`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      query,
      language,
      history,
      report_context: reportContext ?? null,
      conversation_id: conversationId ?? null,
    }),
  });

  if (!response.ok) {
    throw new Error(`Chat API error: ${response.status} ${response.statusText}`);
  }

  if (!response.body) {
    throw new Error("Response body is null — streaming not supported");
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder("utf-8");
  let buffer = "";

  try {
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split("\n");
      // Keep the last (possibly incomplete) line in the buffer
      buffer = lines.pop() ?? "";

      for (const line of lines) {
        const trimmed = line.trim();
        if (!trimmed.startsWith("data:")) continue;

        const jsonStr = trimmed.slice(5).trim();
        if (!jsonStr) continue;

        try {
          const data = JSON.parse(jsonStr);
          if (data.type === "error") {
            yield { type: "error", message: data.message };
            return;
          }
          yield data as SSEEvent;
        } catch {
          // Malformed JSON — skip silently
        }
      }
    }
  } finally {
    reader.releaseLock();
  }
}

// ---------------------------------------------------------------------------
// Reports — PDF upload
// ---------------------------------------------------------------------------
export async function uploadReport(file: File): Promise<UploadResult> {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(`${API_URL}/api/v1/reports/upload`, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: "Unknown error" }));
    throw new Error(error.detail ?? `Upload failed: ${response.status}`);
  }

  return response.json();
}

// ---------------------------------------------------------------------------
// History
// ---------------------------------------------------------------------------
export async function getConversationHistory(conversationId: string) {
  const response = await fetch(`${API_URL}/api/v1/chat/conversations/${conversationId}/messages`);
  if (!response.ok) {
    throw new Error(`Failed to fetch history: ${response.status}`);
  }
  return response.json();
}
