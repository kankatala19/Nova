import React from "react";
import Plot from "react-plotly.js";

export default function Chart({ figure }) {
  if (!figure) return null;
  const layout = {
    ...(figure.layout || {}),
    paper_bgcolor: "rgba(0,0,0,0)",
    plot_bgcolor: "rgba(0,0,0,0)",
    font: { color: "#cbd5e1" },
    margin: { l: 40, r: 20, t: 30, b: 40 },
  };
  return (
    <div className="bg-slate-900/60 rounded-xl border border-slate-800 p-2">
      <Plot
        data={figure.data}
        layout={layout}
        config={{ displayModeBar: false, responsive: true }}
        style={{ width: "100%", height: "320px" }}
        useResizeHandler
      />
    </div>
  );
}
