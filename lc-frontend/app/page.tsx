"use client";

import { useState } from "react";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000";

export default function Page() {
  const [q, setQ] = useState("");
  const [answer, setAnswer] = useState("");

  async function ask() {
    setAnswer("");
    const res = await fetch(`${API_BASE}/chat/stream`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ input: { input: q } }),
    });

    if (!res.ok || !res.body) {
      setAnswer("Request failed.");
      return;
    }

    const reader = res.body.getReader();
    const decoder = new TextDecoder();

    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      const chunk = decoder.decode(value, { stream: true });
      chunk.split("\n").forEach((line) => {
        if (!line.startsWith("data:")) return;
        try {
          const payload = JSON.parse(line.slice(5).trim());
          const token = payload?.data?.chunk?.content ?? "";
          if (token) setAnswer((prev) => prev + token);
        } catch {}
      });
    }
  }

  return (
    <main style={{ maxWidth: 720, margin: "40px auto", fontFamily: "system-ui" }}>
      <h1>LangChain Chat</h1>
      <div style={{ display: "flex", gap: 8 }}>
        <input
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="Ask something…"
          style={{ flex: 1, padding: 10, fontSize: 16 }}
        />
        <button onClick={ask} style={{ padding: 10, fontSize: 16 }}>Send</button>
      </div>
      <h3>Answer</h3>
      <div style={{ whiteSpace: "pre-wrap", border: "1px solid #ddd", padding: 12, borderRadius: 8, minHeight: 160 }}>
        {answer}
      </div>
    </main>
  );
}
