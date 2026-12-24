export function Overview({ data }: { data: { logs: unknown[]; alerts: { t: string; level: string; msg: string }[]; index: { object: string; track?: number; t: string }[] } }) {
  const seen = data.index.filter(r => r.object !== "none");
  const counts: Record<string, Set<string>> = {};
  seen.forEach(r => (counts[r.object] ??= new Set()).add(r.track ? String(r.track) : r.t));
  const bars = Object.entries(counts).map(([k, v]) => [k, v.size] as const);
  const max = Math.max(1, ...bars.map(b => b[1]));
  const color: Record<string, string> = { critical: "bg-red-700", high: "bg-orange-500", medium: "bg-yellow-500" };
  const tiles = [["Alerts", data.alerts.length], ["Critical", data.alerts.filter(a => a.level === "critical").length], ["Log entries", data.logs.length], ["Object types", bars.length]] as const;
  return (
    <section className="space-y-4">
      <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
        {tiles.map(([label, n]) => <div key={label} className="rounded-xl bg-white p-4 shadow"><p className="text-3xl font-extrabold">{n}</p><p>{label}</p></div>)}
      </div>
      <div className="rounded-xl bg-white p-4 shadow">
        <h2 className="text-xl font-semibold">{data.index.some(r => r.track) ? "Tracks by object" : "Sightings by object"}</h2>
        {bars.map(([k, n]) => <div key={k} className="mt-2 flex items-center gap-3"><span className="w-24">{k}</span><div className="h-4 flex-1 rounded bg-slate-200"><div className="h-4 rounded bg-[#0f2a3a]" style={{ width: `${(n / max) * 100}%` }} /></div><span>{n}</span></div>)}
      </div>
      <div className="rounded-xl bg-white p-4 shadow">
        <h2 className="text-xl font-semibold">Alert timeline</h2>
        <ol className="mt-2 flex gap-3 overflow-x-auto">{data.alerts.map((a, i) => <li key={i} className="w-40 shrink-0"><div className={`h-2 rounded ${color[a.level]}`} /><p className="font-semibold">{a.t.slice(11, 19)}</p><p className="text-sm">{a.msg}</p></li>)}</ol>
      </div>
    </section>
  );
}
