"use client";

import type { PipelineState } from "@/lib/types";

const NODE_LABELS: Record<string, string> = {
  extract: "Extracting requirements",
  design: "Designing architecture",
  cost: "Estimating cost",
  diagram: "Rendering diagram",
  proposal: "Writing proposal",
  pipeline: "Pipeline",
  session: "Session",
};

interface Props {
  state: PipelineState;
  onReset: () => void;
}

export function ProgressTimeline({ state, onReset }: Props) {
  if (state.events.length === 0 && !state.error) {
    return null;
  }
  const byNode = new Map<string, { status: string; progress: number }>();
  for (const ev of state.events) {
    byNode.set(ev.node, { status: ev.status, progress: ev.progress });
  }
  const orderedNodes = ["extract", "design", "cost", "diagram", "proposal"];

  return (
    <div className="card p-6">
      <div className="flex items-center justify-between">
        <h2 className="text-base font-semibold text-slate-700">
          Live progress
        </h2>
        <button
          onClick={onReset}
          className="text-xs font-medium text-slate-400 hover:text-slate-600"
        >
          Reset
        </button>
      </div>

      <div className="mt-4 grid grid-cols-1 gap-3 md:grid-cols-5">
        {orderedNodes.map((n) => {
          const entry = byNode.get(n);
          return (
            <div
              key={n}
              data-node={n}
              className="agent-pill"
              data-status={entry?.status || "pending"}
            >
              <span className="inline-block h-2 w-2 rounded-full bg-current" />
              <span>{NODE_LABELS[n]}</span>
              <span className="ml-auto text-xs">
                {entry?.status || "pending"}
              </span>
            </div>
          );
        })}
      </div>

      {state.error && (
        <div className="mt-3 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          {state.error}
        </div>
      )}

      <ul className="mt-4 max-h-32 overflow-y-auto text-xs text-slate-500">
        {state.events.slice().reverse().slice(0, 12).map((ev, i) => (
          <li key={`${ev.timestamp ?? i}-${i}`} className="font-mono">
            {ev.timestamp} [{ev.node}] {ev.status}
          </li>
        ))}
      </ul>
    </div>
  );
}
