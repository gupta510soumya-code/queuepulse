import { useCallback, useEffect, useState } from "react";
import { Clock, MapPin, Users } from "lucide-react";
import { apiRequest } from "../api/client";
import type { Queue, QueueToken } from "../types";

export function QueuesPage() {
  const [queues, setQueues] = useState<Queue[]>([]);
  const [tokens, setTokens] = useState<QueueToken[]>([]);
  const [error, setError] = useState("");
  const [busyId, setBusyId] = useState<number | null>(null);

  const loadData = useCallback(async () => {
    try {
      const [qData, tData] = await Promise.all([
        apiRequest<Queue[]>("/queues"),
        apiRequest<QueueToken[]>("/tokens/me"),
      ]);
      setQueues(qData);
      setTokens(tData);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load queues");
    }
  }, []);

  useEffect(() => {
    loadData();
    const timer = setInterval(loadData, 5000);
    return () => clearInterval(timer);
  }, [loadData]);

  async function handleJoin(queueId: number) {
    setError("");
    setBusyId(queueId);
    try {
      await apiRequest<QueueToken>(`/queues/${queueId}/tokens`, {
        method: "POST",
      });
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not join queue");
    } finally {
      setBusyId(null);
    }
  }

  async function handleCancel(tokenId: number) {
    setError("");
    setBusyId(tokenId);
    try {
      await apiRequest<QueueToken>(`/tokens/${tokenId}/cancel`, {
        method: "PATCH",
      });
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not cancel token");
    } finally {
      setBusyId(null);
    }
  }

  const activeTokens = tokens.filter(
    (t) => t.status === "waiting" || t.status === "called"
  );
  const pastTokens = tokens.filter(
    (t) => t.status === "completed" || t.status === "cancelled"
  );
  const queueMap = new Map(queues.map((q) => [q.id, q]));

  return (
    <main className="mx-auto max-w-6xl px-4 py-8">
      <h1 className="text-3xl font-semibold text-white">Live Queues</h1>
      <p className="mt-1 text-sm text-slate-400">
        Track, join, and manage your railway ticket counter tokens in real time.
      </p>

      {error && (
        <div className="mt-4 rounded-lg border border-red-500/30 bg-red-500/10 px-4 py-2.5 text-sm text-red-400">
          {error}
        </div>
      )}

      <div className="mt-6 grid gap-6 lg:grid-cols-5">
        {/* Left: Active Queues */}
        <section className="space-y-4 lg:col-span-3">
          {queues.map((q) => {
            const hasActive = activeTokens.some((t) => t.queue_id === q.id);
            return (
              <div
                key={q.id}
                className="rounded-2xl border border-slate-800 bg-[#131b2e] p-5"
              >
                <h2 className="text-lg font-medium text-white">{q.name}</h2>
                <p className="mt-1 flex items-center gap-1.5 text-sm text-slate-400">
                  <MapPin className="h-4 w-4" />
                  {q.location}
                </p>

                <div className="mt-4 grid grid-cols-3 gap-3 text-sm">
                  <div>
                    <div className="text-slate-400">Now Serving</div>
                    <div className="mt-0.5 text-lg font-semibold text-blue-400">
                      #{q.current_token_number}
                    </div>
                  </div>
                  <div>
                    <div className="text-slate-400">Waiting</div>
                    <div className="mt-0.5 flex items-center gap-1.5 text-lg font-semibold text-white">
                      <Users className="h-4 w-4 text-slate-400" />
                      {q.waiting_count}
                    </div>
                  </div>
                  <div>
                    <div className="text-slate-400">Est. Wait</div>
                    <div className="mt-0.5 flex items-center gap-1.5 text-lg font-semibold text-white">
                      <Clock className="h-4 w-4 text-slate-400" />
                      {q.estimated_wait_minutes} min
                    </div>
                  </div>
                </div>

                <button
                  onClick={() => handleJoin(q.id)}
                  disabled={hasActive || busyId === q.id}
                  className="mt-5 w-full rounded-lg bg-blue-600 py-2.5 text-sm font-medium text-white hover:bg-blue-500 disabled:bg-slate-800 disabled:text-slate-500 transition cursor-pointer"
                >
                  {hasActive
                    ? "Already Joined"
                    : busyId === q.id
                    ? "Joining..."
                    : "Join Queue"}
                </button>
              </div>
            );
          })}
        </section>

        {/* Right: Active Token + History */}
        <section className="space-y-4 lg:col-span-2">
          <h2 className="text-lg font-medium text-white">Your Active Token</h2>

          {activeTokens.length === 0 ? (
            <div className="rounded-2xl border border-dashed border-slate-700 bg-[#131b2e]/50 p-6 text-center text-sm text-slate-400">
              No active token yet. Join any counter on the left to get in line.
            </div>
          ) : (
            activeTokens.map((t) => {
              const q = queueMap.get(t.queue_id);
              const ahead = q
                ? Math.max(0, t.token_number - q.current_token_number - 1)
                : 0;
              return (
                <div
                  key={t.id}
                  className="rounded-2xl border border-blue-500/40 bg-[#131b2e] p-6"
                >
                  <div className="flex items-start justify-between">
                    <div>
                      <div className="font-medium text-white">
                        {q?.name ?? `Queue #${t.queue_id}`}
                      </div>
                      <div className="text-xs text-slate-400">{q?.location}</div>
                    </div>
                    <span
                      className={`rounded-full px-2.5 py-0.5 text-xs font-medium uppercase ${
                        t.status === "called"
                          ? "bg-blue-500 text-white"
                          : "bg-blue-500/15 text-blue-400"
                      }`}
                    >
                      {t.status}
                    </span>
                  </div>

                  <div className="my-6 text-center text-6xl font-bold tracking-tight text-white">
                    #{t.token_number}
                  </div>

                  <div className="rounded-xl bg-[#090d16] p-3 text-center text-sm">
                    {t.status === "called" ? (
                      <span className="font-medium text-blue-400">
                        It&apos;s your turn! Please proceed to the counter.
                      </span>
                    ) : (
                      <span className="text-slate-300">
                        {ahead} ahead of you · Serving #{q?.current_token_number ?? 0}
                      </span>
                    )}
                  </div>

                  {t.status === "waiting" && (
                    <button
                      onClick={() => handleCancel(t.id)}
                      disabled={busyId === t.id}
                      className="mt-4 w-full rounded-lg border border-red-500/40 py-2 text-sm text-red-400 hover:bg-red-500/10 disabled:opacity-50 transition cursor-pointer"
                    >
                      {busyId === t.id ? "Cancelling..." : "Cancel Token"}
                    </button>
                  )}
                </div>
              );
            })
          )}

          {pastTokens.length > 0 && (
            <div className="pt-2">
              <h3 className="mb-2 text-sm font-medium text-slate-400">
                Recent History
              </h3>
              <div className="space-y-2">
                {pastTokens.slice(0, 5).map((t) => (
                  <div
                    key={t.id}
                    className="flex items-center justify-between rounded-xl border border-slate-800 bg-[#131b2e] px-4 py-2.5 text-sm"
                  >
                    <span className="text-slate-200">
                      {queueMap.get(t.queue_id)?.name ?? `Queue #${t.queue_id}`} —{" "}
                      <span className="font-medium">#{t.token_number}</span>
                    </span>
                    <span className="text-xs uppercase text-slate-400">
                      {t.status}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </section>
      </div>
    </main>
  );
}