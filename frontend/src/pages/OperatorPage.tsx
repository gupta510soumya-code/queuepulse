import { useCallback, useEffect, useState } from "react";
import { ArrowRight } from "lucide-react";
import { apiRequest } from "../api/client";
import type { CallNextResponse, Queue } from "../types";

export function OperatorPage() {
  const [queues, setQueues] = useState<Queue[]>([]);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [feedback, setFeedback] = useState("");
  const [error, setError] = useState("");
  const [calling, setCalling] = useState(false);

  const loadQueues = useCallback(async () => {
    try {
      const data = await apiRequest<Queue[]>("/queues");
      setQueues(data);
      setSelectedId((prev) => prev ?? data[0]?.id ?? null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load queues");
    }
  }, []);

  useEffect(() => {
    loadQueues();
    const timer = setInterval(loadQueues, 5000);
    return () => clearInterval(timer);
  }, [loadQueues]);

  async function handleCallNext() {
    if (!selectedId) return;
    setError("");
    setFeedback("");
    setCalling(true);
    try {
      const res = await apiRequest<CallNextResponse>(
        `/queues/${selectedId}/call-next`,
        { method: "POST" }
      );
      setFeedback(res.message);
      await loadQueues();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not call next token");
    } finally {
      setCalling(false);
    }
  }

  const activeQueue = queues.find((q) => q.id === selectedId);

  return (
    <main className="mx-auto grid max-w-6xl gap-6 px-4 py-8 lg:grid-cols-4">
      {/* Sidebar: Managed Queues */}
      <aside className="space-y-2 lg:col-span-1">
        <div className="mb-3 text-xs font-semibold uppercase tracking-wider text-slate-400">
          Managed Queues
        </div>
        {queues.map((q) => (
          <button
            key={q.id}
            onClick={() => {
              setSelectedId(q.id);
              setFeedback("");
              setError("");
            }}
            className={`w-full rounded-xl border p-3.5 text-left transition cursor-pointer ${
              q.id === selectedId
                ? "border-blue-500/60 bg-blue-500/10"
                : "border-slate-800 bg-[#131b2e] hover:border-slate-700"
            }`}
          >
            <div className="font-medium text-white">{q.name}</div>
            <div className="mt-1 text-xs text-slate-400">
              {q.waiting_count} waiting · Serving #{q.current_token_number}
            </div>
          </button>
        ))}
      </aside>

      {/* Main Workspace */}
      <section className="lg:col-span-3">
        {activeQueue ? (
          <div className="rounded-2xl border border-slate-800 bg-[#131b2e] p-8">
            <h1 className="text-2xl font-semibold text-white">
              {activeQueue.name}
            </h1>
            <p className="mt-1 text-sm text-slate-400">
              {activeQueue.location} · {activeQueue.waiting_count} waiting · Est.{" "}
              {activeQueue.estimated_wait_minutes} min
            </p>

            {error && (
              <div className="mt-4 rounded-lg border border-red-500/30 bg-red-500/10 px-4 py-2 text-sm text-red-400">
                {error}
              </div>
            )}
            {feedback && (
              <div className="mt-4 rounded-lg border border-blue-500/30 bg-blue-500/10 px-4 py-2 text-sm text-blue-300">
                {feedback}
              </div>
            )}

            <div className="mt-8 flex flex-col items-start justify-between gap-6 rounded-2xl border border-slate-800 bg-[#090d16] p-6 sm:flex-row sm:items-center">
              <div>
                <div className="text-xs font-medium uppercase tracking-wider text-slate-400">
                  Now Serving
                </div>
                <div className="mt-1 text-6xl font-bold text-white">
                  #{activeQueue.current_token_number}
                </div>
              </div>

              <button
                onClick={handleCallNext}
                disabled={calling}
                className="flex items-center gap-2 rounded-xl bg-blue-600 px-6 py-3.5 font-medium text-white hover:bg-blue-500 disabled:opacity-50 transition cursor-pointer"
              >
                {calling ? "Calling..." : "Call Next Token"}
                <ArrowRight className="h-4 w-4" />
              </button>
            </div>
          </div>
        ) : (
          <div className="rounded-2xl border border-slate-800 bg-[#131b2e] p-8 text-slate-400">
            Select a queue to manage.
          </div>
        )}
      </section>
    </main>
  );
}