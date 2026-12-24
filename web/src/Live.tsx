import { useState } from "react";

export function Nav() {
  return (
    <header className="sticky top-0 z-20 flex items-center justify-between bg-[#0f2a3a] px-6 py-3 text-white">
      <strong className="text-lg">Perimeter</strong>
      <a href="#live" className="rounded-full bg-orange-600 px-4 py-1 font-semibold">Connect drone</a>
    </header>
  );
}

export function Live() {
  const [url, setUrl] = useState("");
  const [src, setSrc] = useState("");
  const [error, setError] = useState("");
  const connect = (s: string) => { setError(""); setSrc(s); };
  return (
    <section id="live" className="scroll-mt-16 rounded-2xl bg-[#0f2a3a] p-5 text-white shadow-xl">
      <h2 className="text-2xl font-semibold">Connect your drone</h2>
      <p className="text-slate-300">Paste the drone's RTSP or HTTP stream address, or test with this computer's camera.</p>
      <div className="mt-3 flex flex-wrap gap-2">
        <input aria-label="Stream address" value={url} onChange={e => setUrl(e.target.value)} placeholder="rtsp://192.168.1.10:554/live" className="min-w-0 flex-1 rounded-lg bg-white p-2 text-black" />
        <button disabled={!url} onClick={() => connect(url)} className="rounded-lg bg-orange-600 px-4 py-2 font-semibold disabled:opacity-50">Connect</button>
        <button onClick={() => connect("0")} className="rounded-lg border px-4 py-2">Use webcam</button>
        {src && <button onClick={() => setSrc("")} className="rounded-lg border border-red-400 px-4 py-2">Disconnect</button>}
      </div>
      {src
        ? <img className="mt-4 w-full rounded-xl" alt="Live feed with detections" src={`/api/live?src=${encodeURIComponent(src)}`} onError={() => { setSrc(""); setError("Could not connect. Live feed works only when the app runs on your network."); }} />
        : <div className="mt-4 grid h-48 place-items-center rounded-xl border border-dashed border-slate-500 text-slate-400">No feed connected</div>}
      <p role="alert" className="mt-2 text-orange-300">{error}</p>
    </section>
  );
}
