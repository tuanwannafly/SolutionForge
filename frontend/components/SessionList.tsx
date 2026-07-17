"use client";

import { useEffect, useState } from "react";
import { fetchSessions } from "@/lib/api";
import type { SessionListItem } from "@/lib/types";

interface Props {
  refreshSignal?: number;
}

export function SessionList({ refreshSignal }: Props) {
  const [items, setItems] = useState<SessionListItem[]>([]);
  const [degraded, setDegraded] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    fetchSessions()
      .then((res) => {
        if (cancelled) return;
        setItems(res.items ?? []);
        setDegraded(Boolean(res.degraded));
      })
      .catch((err) => {
        if (cancelled) return;
        console.warn("sessions fetch failed", err);
        setDegraded(true);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [refreshSignal]);

  return (
    <div className="card p-6">
      <h2 className="text-base font-semibold text-slate-700">Recent sessions</h2>
      {loading && (
        <p className="mt-3 text-xs text-slate-400">Loading...</p>
      )}
      {degraded && (
        <p className="mt-3 text-xs text-amber-600">
          Session history unavailable (database may be down). Recent runs are still
          available via the dashboard above until the backend restarts.
        </p>
      )}
      {!loading && items.length === 0 && !degraded && (
        <p className="mt-3 text-xs text-slate-400">No sessions yet. Submit a brief to start one.</p>
      )}
      <ul className="mt-3 space-y-2">
        {items.map((s) => (
          <li
            key={s.id}
            className="flex items-start gap-3 rounded-lg border border-slate-100 p-3 text-xs"
          >
            <div className="flex-1">
              <div className="font-mono text-[10px] text-slate-400">{s.id.slice(0, 8)}</div>
              <div className="mt-1 text-slate-700">{s.brief_excerpt || "(empty brief)"}</div>
              <div className="mt-1 text-slate-400">
                {s.created_at} -- <span className="font-medium">{s.status}</span>
              </div>
            </div>
            <a
              className="rounded-md border border-slate-200 px-2 py-1 text-[11px] text-slate-500 hover:bg-slate-50"
              href={`/api/v1/sessions/${s.id}/pdf`}
            >
              PDF
            </a>
            <a
              className="rounded-md border border-slate-200 px-2 py-1 text-[11px] text-slate-500 hover:bg-slate-50"
              href={`/api/v1/sessions/${s.id}/markdown`}
            >
              MD
            </a>
          </li>
        ))}
      </ul>
    </div>
  );
}
