import React, { useState } from "react";
import Upload from "./components/Upload";
import Preview from "./components/Preview";
import Chat from "./components/Chat";

export default function App() {
  const [dataset, setDataset] = useState(null);

  const agents = [
    { name: "Router", color: "bg-indigo-500" },
    { name: "Insight", color: "bg-emerald-500" },
    { name: "Stats", color: "bg-amber-500" },
    { name: "Visuals", color: "bg-pink-500" },
    { name: "Cleaning", color: "bg-blue-500" },
  ];

  return (
    <div className="min-h-screen text-slate-100">
      <header className="px-6 py-4 glass-card border-x-0 border-t-0 flex items-center justify-between sticky top-0 z-10">
        <div className="flex items-center gap-4">
          <h1 className="text-2xl font-black tracking-tighter">
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-indigo-400 to-violet-400">Data</span>Nova
          </h1>
          <div className="hidden md:flex items-center gap-2 border-l border-slate-700 pl-4">
            {agents.map((a) => (
              <span key={a.name} className="flex items-center gap-1.5 px-2 py-1 rounded-md bg-slate-800/50 border border-slate-700/50 text-[10px] font-medium text-slate-400">
                <span className={`w-1.5 h-1.5 rounded-full ${a.color}`} />
                {a.name} Agent
              </span>
            ))}
          </div>
        </div>
        <span className="text-xs font-mono text-slate-500 bg-slate-800/50 px-2 py-1 rounded border border-slate-700">v2.0 Multi-Agent</span>
      </header>

      <main className="grid lg:grid-cols-2 gap-6 p-6 max-w-[1400px] mx-auto animate-in fade-in duration-700">
        <section className="space-y-6">
          <div className="glass-card rounded-2xl p-6">
            <Upload onUploaded={setDataset} />
          </div>
          {dataset && (
            <div className="glass-card rounded-2xl overflow-hidden">
              <Preview preview={dataset.preview} filename={dataset.filename} />
            </div>
          )}
        </section>
        
        <section className="glass-card rounded-2xl p-6 h-[80vh] flex flex-col relative overflow-hidden">
          <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-indigo-500 via-purple-500 to-pink-500 opacity-50" />
          <Chat datasetId={dataset?.dataset_id} />
        </section>
      </main>
    </div>
  );
}
