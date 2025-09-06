"use client";
import { useState } from "react";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE ?? "/api"; // works with proxy or direct

export default function Page() {
  const [q, setQ] = useState("");
  const [answer, setAnswer] = useState("");
  const [err, setErr] = useState<string | null>(null);

async function ask() {
  setAnswer("");

  try {
    const res = await fetch(`${API_BASE}/chat/stream`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ input: { input: q } }),
    });

    if (!res.ok) {
      throw new Error(`HTTP ${res.status}`);
    }

    // Handle server-sent events
    const reader = res.body?.getReader();
    const decoder = new TextDecoder();
    
    if (!reader) {
      throw new Error("No reader available");
    }

    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      
      const chunk = decoder.decode(value);
      const lines = chunk.split('\n').filter(line => line.trim() !== '');
      
      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const data = line.slice(6);
          if (data === '[DONE]') break;
          
          try {
            const parsed = JSON.parse(data);
            setAnswer(prev => prev + (parsed.content || ''));
          } catch (e) {
            console.warn('Failed to parse chunk:', data);
          }
        }
      }
    }

  } catch (e: any) {
    setAnswer(`Error: ${e.message}`);
  }
}

 return (
    <div style={{ minHeight: "100vh", display: "flex", flexDirection: "column" }}>
      <main style={{ 
        maxWidth: "800px", 
        margin: "0 auto",
        padding: "20px",
        width: "100%",
        flex: 1,
        display: "flex",
        flexDirection: "column"
      }}>
        <h1 style={{ 
          textAlign: "center", 
          fontSize: "2rem", 
          marginBottom: "2rem",
          fontWeight: "600"
        }}>
          AI Chat Assistant
        </h1>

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
