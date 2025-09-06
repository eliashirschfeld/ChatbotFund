"use client";
import { useEffect, useRef, useState } from "react";
import { availableModels, type ModelId } from "../config/models";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE ?? "/api"; 

export default function Page() {
  const [q, setQ] = useState("");
  const [answer, setAnswer] = useState("");
  const [model, setModel] = useState<ModelId>("gemini");
  const [err, setErr] = useState<string | null>(null);
  const [isStreaming, setIsStreaming] = useState(false);

    
  // Abort controller for Cancel button
  const abortRef = useRef<AbortController | null>(null);

  
  // For auto-scroll
  const containerRef = useRef<HTMLDivElement | null>(null);
  const rafRef = useRef<number | null>(null);
  const scheduleScrollToBottom = () => {
    if (rafRef.current != null) return;
    rafRef.current = requestAnimationFrame(() => {
      rafRef.current = null;
      const el = containerRef.current;
      if (!el) return;
      el.scrollTop = el.scrollHeight;
    });
  };

  // Clean up on unmount
  useEffect(() => {
    return () => {
      if (abortRef.current) abortRef.current.abort();
      if (rafRef.current) cancelAnimationFrame(rafRef.current);
    };
  }, []);

  async function ask() {
    setAnswer("");
    setErr(null);

    const res = await fetch(`${API_BASE}/chat/stream`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        input: { input: q },
        model: model, // harmless if backend ignores it
      }),
    });

    if (!res.ok || !res.body) {
      setErr(`HTTP ${res.status} ${res.statusText}`);
      return;
    }

    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";

    const processBuffer = () => {
      // Handle both \n\n and \r\n\r\n as SSE frame separators
      let sepIndex;
      while (
        (sepIndex = buffer.indexOf("\n\n")) !== -1 ||
        (sepIndex = buffer.indexOf("\r\n\r\n")) !== -1
      ) {
        const frame = buffer.slice(0, sepIndex);
        buffer = buffer.slice(sepIndex + (buffer[sepIndex] === "\r" ? 4 : 2));

        // Parse only data: lines
        for (const rawLine of frame.split(/\r?\n/)) {
          const line = rawLine.trim();
          if (!line.startsWith("data:")) continue;

          const jsonText = line.slice(5).trim();
          if (!jsonText || jsonText === "[DONE]") continue;

          try {
            const payload = JSON.parse(jsonText);

            // Try common paths LangServe emits
            const token =
              payload?.data?.chunk?.content ??
              payload?.data?.content ??
              payload?.content ??
              "";

            if (token) setAnswer((prev) => prev + token);
          } catch {
            // ignore partials/keepalives
          }
        }
      }
    };

    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      processBuffer();
    }

    // Flush any last partial frame
    buffer += decoder.decode();
    processBuffer();
  }

 return (
    <div style={{ minHeight: "100vh", display: "flex", flexDirection: "column" }}>
      <main style={{ maxWidth: "800px", margin: "0 auto", padding: "20px", width: "100%", flex: 1, display: "flex", flexDirection: "column" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "2rem" }}>
          <h1 style={{ fontSize: "2rem", fontWeight: "600" }}>AI Chat Assistant</h1>
          <select
            value={model}
            onChange={(e) => setModel(e.target.value as ModelId)}
            className="chat-input"
            style={{ padding: "8px 12px", width: "auto" }}
          >
            {availableModels.map(m => (
              <option key={m.id} value={m.id}>{m.name}</option>
            ))}
          </select>
        </div>
        <div style={{ flex: 1 }}>
          <div className="chat-message" style={{ 
            whiteSpace: "pre-wrap", 
            fontSize: "1rem",
            lineHeight: "1.5",
            minHeight: "200px",
            marginBottom: "2rem"
          }}>
            {answer || "Ask me anything..."}
          </div>
        </div>

        <div style={{ 
          position: "sticky", 
          bottom: "20px",
          padding: "20px 0"
        }}>
          <div style={{ 
            display: "flex", 
            gap: "8px",
            maxWidth: "800px",
            margin: "0 auto"
          }}>
            <input
              className="chat-input"
              value={q}
              onChange={(e) => setQ(e.target.value)}
              placeholder="Type your message here..."
              style={{ 
                flex: 1, 
                padding: "12px 16px", 
                fontSize: "1rem",
              }}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault();
                  ask();
                }
              }}
            />
            <button
              className="chat-button"
              onClick={ask}
              style={{ 
                padding: "12px 24px", 
                fontSize: "1rem",
                fontWeight: "500"
              }}
            >
              Send
            </button>
          </div>
          {err && (
            <p style={{ 
              color: "crimson", 
              marginTop: "8px",
              textAlign: "center" 
            }}>
              {err}
            </p>
          )}
        </div>
      </main>
    </div>
  );
}
