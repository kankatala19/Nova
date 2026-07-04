import React, { useRef, useState } from "react";
import { uploadCsv } from "../api";

export default function Upload({ onUploaded }) {
  const inputRef = useRef(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleFile(file) {
    if (!file) return;
    setLoading(true); setError("");
    try {
      const data = await uploadCsv(file);
      onUploaded(data);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div
      onDragOver={(e) => e.preventDefault()}
      onDrop={(e) => { e.preventDefault(); handleFile(e.dataTransfer.files?.[0]); }}
      className="border-2 border-dashed border-slate-700 rounded-xl p-8 text-center bg-slate-900/40"
    >
      <p className="text-slate-300 mb-3">Drop a CSV here or</p>
      <button
        onClick={() => inputRef.current?.click()}
        disabled={loading}
        className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white disabled:opacity-50"
      >
        {loading ? "Uploading…" : "Choose CSV"}
      </button>
      <input
        ref={inputRef}
        type="file"
        accept=".csv"
        className="hidden"
        onChange={(e) => handleFile(e.target.files?.[0])}
      />
      {error && <p className="text-red-400 mt-3 text-sm">{error}</p>}
    </div>
  );
}
