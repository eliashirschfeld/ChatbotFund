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
    if (!q.trim()) {
        setErr("Please enter a message");
        return;
    }

    setAnswer("");
    setErr(null);
    setIsStreaming(true);

    try {
        const abortController = new AbortController();
        abortRef.current = abortController;

        const res = await fetch(`${API_BASE}/chat/stream`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                input: q,
                model: model
            }),
            signal: abortController.signal
        });

        if (!res.ok) {
            throw new Error(`HTTP ${res.status} ${res.statusText}`);
        }

        const reader = res.body?.getReader();
        if (!reader) {
            throw new Error('No reader available');
        }

        const decoder = new TextDecoder();
        let buffer = '';

        while (true) {
            const { value, done } = await reader.read();
            if (done) break;

            // Append new chunks to buffer and split by newlines
            buffer += decoder.decode(value, { stream: true });
            const lines = buffer.split('\n');
            
            // Process all complete lines
            for (let i = 0; i < lines.length - 1; i++) {
                const line = lines[i].trim();
                if (line) {
                    try {
                        const chunk = JSON.parse(line);
                        if (chunk.error) {
                            throw new Error(chunk.error);
                        }
                        if (chunk.content) {
                            setAnswer(prev => prev + chunk.content);
                            scheduleScrollToBottom();
                        }
                    } catch (e) {
                        console.error('Error parsing chunk:', e);
                    }
                }
            }
            
            // Keep the last incomplete line in the buffer
            buffer = lines[lines.length - 1];
        }

        // Process any remaining buffer content
        if (buffer.trim()) {
            try {
                const chunk = JSON.parse(buffer.trim());
                if (chunk.error) {
                    throw new Error(chunk.error);
                }
                if (chunk.content) {
                    setAnswer(prev => prev + chunk.content);
                    scheduleScrollToBottom();
                }
            } catch (e) {
                console.error('Error parsing final chunk:', e);
            }
        }

    } catch (error) {
        if (typeof error === "object" && error !== null && "name" in error && (error as any).name === 'AbortError') {
            setErr('Request cancelled');
        } else if (typeof error === "object" && error !== null && "message" in error) {
            setErr((error as any).message);
        } else {
            setErr('An unknown error occurred');
        }
    } finally {
        setIsStreaming(false);
        abortRef.current = null;
    }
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
            {isStreaming ? (
            <button
                className="chat-button"
                onClick={() => abortRef.current?.abort()}
                style={{ 
                    padding: "12px 24px", 
                    fontSize: "1rem",
                    fontWeight: "500",
                    backgroundColor: "#dc3545"
                }}
            >
                Cancel
            </button>
        ) : (
            <button
                className="chat-button"
                onClick={ask}
                disabled={!q.trim()}
                style={{ 
                    padding: "12px 24px", 
                    fontSize: "1rem",
                    fontWeight: "500",
                    opacity: !q.trim() ? "0.5" : "1"  // Add visual feedback for disabled state
                }}
            >
                Send
            </button>
            )}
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
