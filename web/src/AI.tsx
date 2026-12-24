import { useEffect, useState } from "react";

export function AI({ data }: { data: object }) {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [busy, setBusy] = useState(false);
  useEffect(() => setAnswer(""), [data]);

  async function run(q: string) {
    setBusy(true);
    try {
      const res = await fetch("/api/ai", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ data, question: q }) });
      const out = await res.json();
      setAnswer(res.ok ? out.answer : out.detail);
    } catch { setAnswer("Could not reach the server."); }
    setBusy(false);
  }

  return (
    <section className="rounded-xl bg-white p-4 shadow">
      <h2 className="text-2xl font-semibold">AI analyst</h2>
      <button disabled={busy} onClick={() => run("")} className="mt-3 rounded-lg bg-[#0f2a3a] px-4 py-2 text-white">Explain this footage</button>
      <div className="mt-3 flex gap-2">
        <input aria-label="Question" value={question} onChange={e => setQuestion(e.target.value)} placeholder="What objects were in the video?" className="flex-1 rounded border p-2" />
        <button disabled={busy || !question} onClick={() => run(question)} className="rounded-lg bg-orange-600 px-4 text-white">Ask</button>
      </div>
      <p className="mt-3 whitespace-pre-wrap">{busy ? "Thinking..." : answer}</p>
    </section>
  );
}
