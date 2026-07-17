"use client";

import dynamic from "next/dynamic";
import type { PipelineState } from "@/lib/types";

const MermaidDiagram = dynamic(() => import("./MermaidDiagram"), { ssr: false });

interface Props {
  state: PipelineState;
}

export function ResultsView({ state }: Props) {
  if (!state.result) return null;

  const { requirement, architecture, cost, diagram, proposal_markdown } =
    state.result;

  return (
    <div className="space-y-6">
      {requirement && (
        <section className="card p-6">
          <h2 className="text-base font-semibold text-slate-700">
            Extracted Requirements
          </h2>
          <p className="mt-1 text-sm text-slate-600">{requirement.summary}</p>
          <div className="mt-4 grid grid-cols-2 gap-4 md:grid-cols-4">
            <Stat label="Workload" value={requirement.workload_type} />
            <Stat
              label="Latency p99"
              value={
                requirement.latency_target_ms
                  ? `${requirement.latency_target_ms} ms`
                  : "-"
              }
            />
            <Stat
              label="Budget"
              value={
                requirement.budget?.high_monthly_usd
                  ? `USD ${requirement.budget.high_monthly_usd.toLocaleString()} / mo`
                  : "-"
              }
            />
            <Stat
              label="Compliance"
              value={
                requirement.compliance?.length
                  ? requirement.compliance.join(", ")
                  : "-"
              }
            />
          </div>
        </section>
      )}

      {architecture && (
        <section className="card p-6">
          <h2 className="text-base font-semibold text-slate-700">
            Proposed Architecture
          </h2>
          <p className="mt-1 text-sm text-slate-600">{architecture.overview}</p>
          <ul className="mt-4 space-y-3 text-sm text-slate-700">
            {(architecture.services ?? []).map((svc: any) => (
              <li key={svc.service} className="rounded-lg border border-slate-200 p-3">
                <div className="font-semibold text-slate-800">{svc.service}</div>
                <div className="text-slate-600">{svc.rationale}</div>
                {svc.citations && svc.citations.length > 0 && (
                  <div className="mt-1 text-xs text-slate-400">
                    Citations: {svc.citations.map((c: any) => c.source_doc).join(", ")}
                  </div>
                )}
              </li>
            ))}
          </ul>
        </section>
      )}

      {diagram && diagram.format === "mermaid" && (
        <section className="card p-6">
          <h2 className="text-base font-semibold text-slate-700">
            Architecture Diagram
          </h2>
          <MermaidDiagram source={diagram.source} />
        </section>
      )}

      {cost && (
        <section className="card p-6">
          <h2 className="text-base font-semibold text-slate-700">
            Estimated Cost
          </h2>
          <div className="mt-2 flex gap-6">
            <div>
              <div className="text-xs uppercase tracking-wide text-slate-400">
                Low
              </div>
              <div className="text-2xl font-semibold text-slate-800">
                USD {cost.monthly_total_usd_low?.toLocaleString()}
              </div>
            </div>
            <div>
              <div className="text-xs uppercase tracking-wide text-slate-400">
                High
              </div>
              <div className="text-2xl font-semibold text-slate-800">
                USD {cost.monthly_total_usd_high?.toLocaleString()}
              </div>
            </div>
          </div>
        </section>
      )}

      {proposal_markdown && (
        <section className="card p-6">
          <h2 className="text-base font-semibold text-slate-700">
            Proposal Preview
          </h2>
          <pre className="mt-3 max-h-96 overflow-auto whitespace-pre-wrap rounded-lg bg-slate-50 p-4 text-xs text-slate-700">
            {proposal_markdown}
          </pre>
          <button
            type="button"
            disabled
            className="mt-3 inline-flex items-center rounded-lg border border-slate-200 px-4 py-2 text-xs font-semibold text-slate-500 hover:bg-slate-50 disabled:opacity-50"
            title="PDF download available when the backend has rendered the proposal PDF"
          >
            Download PDF (after backend render)
          </button>
        </section>
      )}
    </div>
  );
}

function Stat({ label, value }: { label: string; value?: string }) {
  return (
    <div>
      <div className="text-xs uppercase tracking-wide text-slate-400">
        {label}
      </div>
      <div className="mt-1 text-sm font-medium text-slate-700">{value}</div>
    </div>
  );
}
