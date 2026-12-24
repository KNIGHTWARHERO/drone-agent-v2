import { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { ContainerScroll } from "@/components/ui/container-scroll-animation";
import "./index.css";
import { Demo } from "./Demo";
import { Demo } from "./Demo";
import { Live, Nav } from "./Live";
import { AI } from "./AI";
import { Overview } from "./Overview";

type Alert = { t: string; level: string; msg: string; action: string };
type Row = { t: string; object: string; track?: number; zone?: string; text?: string };
type Result = { summary?: string; logs: { t: string; msg: string }[]; alerts: Alert[]; index: Row[]; shots?: { sec: number; img: string }[] };
const tone: Record<string, string> = { critical: "border-red-700", high: "border-orange-500", medium: "border-yellow-500" };
const time = (t: string) => t.slice(11, 19);

function App() {
  const [data, setData] = useState<Result>({ logs: [], alerts: [], index: [] });
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [filter, setFilter] = useState("");

  async function load(url: string, init: RequestInit) {
    setBusy(true); setError("");
    try {
      const res = await fetch(url, init);
      if (!res.ok) throw new Error();
      setData(await res.json()); setFilter("");
    } catch { setError("Analysis failed. Uploads are off on the free demo, so use Show analysed clip."); }
    setBusy(false);
  }
  const sample = () => load("/api/run", { method: "POST", headers: { "Content-Type": "application/json" }, body: "{}" });
  
  function upload(file?: File) {
    if (!file) return;
    const body = new FormData(); body.append("file", file);
    load("/api/video", { method: "POST", body });
  }
  const objects = [...new Set(data.index.map(r => r.object))];
  const rows = data.index.filter(r => !filter || r.object === filter);

  return (
    <main className="pb-20">
      <Nav /><Demo onData={setData} /><Demo onData={setData} /><ContainerScroll titleComponent={<>
        <h1 className="text-4xl font-extrabold md:text-6xl">Your property, watched and explained</h1>
        <p className="mt-4 text-lg">Upload drone footage to see what was there, when, and what needs attention.</p>
        <label className="mt-6 inline-block cursor-pointer rounded-lg bg-orange-600 px-6 py-3 font-semibold text-white focus-within:ring-4">
          {busy ? "Analysing…" : "Analyse footage"}
          <input type="file" accept="video/mp4" className="sr-only" disabled={busy} onChange={e => upload(e.target.files?.[0])} />
        </label>
        <button onClick={sample} disabled={busy} className="ml-3 underline">Show sample day</button><button onClick={() => load("/sample.json", {})} disabled={busy} className="ml-3 underline">Show analysed clip</button>
        <p role="alert" className="mt-2 text-red-700">{error}</p>
      </>}>
        <div className="max-h-96 space-y-2 overflow-auto text-white">
          <p className="font-semibold">{data.summary ?? "Sample day alerts"}</p>
          {data.alerts.map((a, i) => (
            <div key={i} className={`border-l-4 bg-white/10 p-3 ${tone[a.level]}`}>
              <p className="font-semibold">{time(a.t)} {a.msg}</p><p className="text-sm text-slate-300">{a.action}</p>
            </div>))}
          {!data.alerts.length && <p>No alerts.</p>}
        </div>
      </ContainerScroll>
      <div className="mx-auto max-w-5xl space-y-10 px-4"><Overview data={data} />
        {!!data.shots?.length && <section><h2 className="text-2xl font-semibold">Detections</h2>
          <div className="mt-3 grid gap-3 sm:grid-cols-2">{data.shots.map(s => <figure key={s.sec}><img className="rounded-lg" src={`data:image/jpeg;base64,${s.img}`} alt={`Detections at ${s.sec} seconds`} /><figcaption>{s.sec}s</figcaption></figure>)}</div></section>}
        <Live /><AI data={data} /><section><h2 className="text-2xl font-semibold">Activity log</h2>
          <ul className="mt-3 divide-y divide-slate-300">{data.logs.map((l, i) => <li key={i} className="py-2">{time(l.t)} {l.msg}</li>)}</ul></section>
        <section><h2 className="text-2xl font-semibold">Frame index</h2>
          <select aria-label="Filter by object" className="mt-3 rounded border bg-white p-2" value={filter} onChange={e => setFilter(e.target.value)}>
            <option value="">All objects</option>{objects.map(o => <option key={o}>{o}</option>)}</select>
          <div className="mt-3 max-h-96 overflow-auto">{rows.map((r, i) => <p key={i} className="border-b border-slate-300 py-1">{time(r.t)} {r.object} {r.track ? `#${r.track}` : `at ${r.zone}: ${r.text}`}</p>)}</div></section>
      </div>
    </main>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
