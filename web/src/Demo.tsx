import { useEffect, useState } from "react";

const clips = ["clip1", "clip2", "clip3"];

export function Demo({ onData }: { onData: (d: any) => void }) {
  const [clip, setClip] = useState(clips[0]);
  const [result, setResult] = useState<any>(null);
  const [sec, setSec] = useState(0);

  useEffect(() => {
    let current = true;
    setResult(null); setSec(0);
    fetch(`/demo/${clip}.json`).then(r => r.json()).then(d => { if (current) { setResult(d); onData(d); } }).catch(() => {});
    return () => { current = false; };
  }, [clip]);

  const frame = result?.frames.filter((f: any) => f.sec <= sec).at(-1);
  const now = result ? new Date(Date.parse("2026-12-25T00:00:00Z") + sec * 1000).toISOString().slice(0, 19) : "";
  const alerts = result?.alerts.filter((a: any) => a.t <= now) ?? [];

  return (
    <section className="bg-[#0f2a3a] p-4 text-white">
      <div className="mx-auto grid max-w-6xl gap-4 md:grid-cols-3">
        <div className="md:col-span-2">
          <div className="mb-2 flex gap-2">{clips.map((c, i) => <button key={c} onClick={() => setClip(c)} className={`rounded-full px-4 py-1 ${c === clip ? "bg-orange-600" : "border"}`}>Clip {i + 1}</button>)}</div>
          <div className="relative">
            <video key={clip} src={`/demo/${clip}.mp4`} autoPlay muted loop playsInline controls className="block w-full rounded-xl" onTimeUpdate={e => setSec(e.currentTarget.currentTime)} />
            {result && <svg viewBox={`0 0 ${result.w} ${result.h}`} className="pointer-events-none absolute inset-0 h-full w-full">
              {frame?.boxes.map((b: any) => <g key={b.id}>
                <rect x={b.box[0]} y={b.box[1]} width={b.box[2] - b.box[0]} height={b.box[3] - b.box[1]} fill="none" stroke="#ff7a1a" strokeWidth={result.w / 400} />
                <text x={b.box[0]} y={b.box[1] - 6} fill="#ff7a1a" fontSize={result.w / 55} fontWeight="bold">{b.label} #{b.id}</text>
              </g>)}
            </svg>}
          </div>
        </div>
        <div className="max-h-96 space-y-2 overflow-auto">
          <h2 className="text-xl font-semibold">Live alerts</h2>
          {[...alerts].reverse().map((a: any, i: number) => <p key={i} className="rounded border-l-4 border-orange-500 bg-white/10 p-2">{a.msg}</p>)}
          {!alerts.length && <p className="text-slate-400">Watching...</p>}
        </div>
      </div>
    </section>
  );
}
