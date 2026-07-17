"use client";

import { useEffect, useState } from "react";
import { deepHealth, ping } from "@/lib/api";

export function BackendStatusPill() {
  const [reachable, setReachable] = useState<boolean | null>(null);
  const [deep, setDeep] = useState<any>(null);

  useEffect(() => {
    let cancelled = false;
    async function refresh() {
      const ok = await ping();
      if (!cancelled) setReachable(ok);
      if (ok) {
        const r = await deepHealth();
        if (!cancelled) setDeep(r.body);
      }
    }
    refresh();
    const id = setInterval(refresh, 30_000);
    return () => {
      cancelled = true;
      clearInterval(id);
    };
  }, []);

  const color = reachable === null
    ? "bg-slate-200 text-slate-500"
    : reachable && deep?.status === "ok"
      ? "bg-emerald-100 text-emerald-700"
      : reachable
        ? "bg-amber-100 text-amber-700"
        : "bg-red-100 text-red-700";

  const label = reachable === null
    ? "checking..."
    : reachable
      ? deep?.status === "ok"
        ? "all deps healthy"
        : "backend degraded"
      : "backend unreachable";

  return (
    <span
      className={`inline-flex items-center gap-2 rounded-full px-3 py-1 text-xs font-medium ${color}`}
      title={deep ? JSON.stringify(deep.dependencies ?? deep) : "checking"}
    >
      <span className="inline-block h-2 w-2 rounded-full bg-current" />
      {label}
    </span>
  );
}
