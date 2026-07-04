import React from "react";

export default function Preview({ preview, filename }) {
  if (!preview) return null;
  const { rows, cols, columns, head } = preview;
  return (
    <div className="bg-slate-900/60 rounded-xl p-4 border border-slate-800">
      <div className="flex items-center justify-between mb-3">
        <h3 className="text-slate-200 font-semibold">{filename}</h3>
        <span className="text-xs text-slate-400">{rows} rows × {cols} cols</span>
      </div>
      <div className="overflow-auto max-h-64 rounded-lg border border-slate-800">
        <table className="min-w-full text-xs">
          <thead className="bg-slate-800/70 text-slate-300">
            <tr>{columns.map((c) => <th key={c} className="px-3 py-2 text-left font-medium">{c}</th>)}</tr>
          </thead>
          <tbody className="text-slate-300">
            {head.map((row, i) => (
              <tr key={i} className="odd:bg-slate-900/40">
                {columns.map((c) => <td key={c} className="px-3 py-1.5 whitespace-nowrap">{String(row[c])}</td>)}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
