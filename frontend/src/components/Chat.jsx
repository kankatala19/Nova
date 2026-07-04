import React, { useState } from "react";
import { analyze } from "../api";
import Chart from "./Chart";

export default function Chat({ datasetId }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  async function send() {
    const q = input.trim();
    if (!q || !datasetId) return;
    setInput(""); setLoading(true);
    setMessages((m) => [...m, { role: "user", content: q }]);
    try {
      const res = await analyze(datasetId, q);
      setMessages((m) => [...m, { role: "assistant", ...res }]);
    } catch (e) {
      setMessages((m) => [...m, { role: "assistant", answer: `Error: ${e.message}` }]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex flex-col h-full">
      <div className="flex-1 overflow-auto space-y-4 p-1">
        {messages.length === 0 && (
          <p className="text-slate-500 text-sm text-center mt-10">
            Ask a question about your dataset, e.g. <em>"What are the top 5 categories by revenue?"</em>
          </p>
        )}
        {messages.map((m, i) => (
          <div key={i} className={m.role === "user" ? "text-right" : "text-left"}>
            <div className={`inline-block max-w-full rounded-2xl px-4 py-2 ${
              m.role === "user" ? "bg-indigo-600 text-white" : "bg-slate-800 text-slate-100"
            }`}>
              <div className="whitespace-pre-wrap text-sm">{m.answer || m.content}</div>
            </div>
            {m.role === "assistant" && m.insights?.length > 0 && (
              <ul className="mt-2 text-xs text-slate-400 list-disc pl-5">
                {m.insights.map((s, j) => <li key={j}>{s}</li>)}
              </ul>
            )}
            {m.role === "assistant" && m.chart && (
              <div className="mt-3"><Chart figure={m.chart} /></div>
            )}
            {m.role === "assistant" && m.metadata?.agents_used && (
              <div className="mt-3 flex flex-wrap gap-2">
                {m.metadata.agents_used.map((a) => (
                  <span key={a} className="text-[9px] uppercase tracking-widest font-bold px-1.5 py-0.5 rounded bg-indigo-500/10 text-indigo-400 border border-indigo-500/20">
                    {a} agent
                  </span>
                ))}
              </div>
            )}
          </div>
        ))}
        {loading && <p className="text-slate-400 text-sm">Analyzing…</p>}
      </div>
      <div className="mt-3 flex gap-2">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && send()}
          placeholder={datasetId ? "Ask a question…" : "Upload a CSV first"}
          disabled={!datasetId || loading}
          className="flex-1 rounded-lg bg-slate-900 border border-slate-700 px-3 py-2 text-slate-100 placeholder-slate-500 disabled:opacity-50"
        />
        <button
          onClick={send}
          disabled={!datasetId || loading}
          className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white disabled:opacity-50"
        >Send</button>
      </div>
    </div>
  );
}
