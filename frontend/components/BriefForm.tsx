"use client";

import { useState } from "react";

interface Props {
  onSubmit: (brief: string) => void;
  disabled?: boolean;
}

const PRESETS = [
  "Fraud detection system for a regional bank: ~2k RPS, sub-200ms p99, MAS-TRM compliance, USD 25k/mo budget, AWS preferred",
  "Serverless IoT ingestion for 50k sensors every 30s; dashboard updates near real-time; prefer managed services",
];

export function BriefForm({ onSubmit, disabled }: Props) {
  const [brief, setBrief] = useState("");

  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        if (brief.trim().length < 10) return;
        onSubmit(brief.trim());
      }}
      className="card p-6"
    >
      <label htmlFor="brief" className="block text-sm font-semibold text-slate-700">
        Customer brief
      </label>
      <p className="mt-1 text-xs text-slate-500">
        Paste a free-text brief. SolutionForge will structure the
        requirements, propose an architecture, estimate cost, render a
        diagram, and draft a one-page proposal.
      </p>
      <textarea
        id="brief"
        value={brief}
        onChange={(e) => setBrief(e.target.value)}
        className="mt-3 block h-40 w-full rounded-lg border border-slate-200 bg-white p-3 text-sm shadow-sm focus:border-brand-500 focus:outline-none focus:ring-1 focus:ring-brand-500"
        placeholder="e.g. We are a regional bank in Singapore and need a real-time fraud detection system..."
      />

      <div className="mt-3 flex flex-wrap gap-2">
        {PRESETS.map((p) => (
          <button
            type="button"
            key={p}
            onClick={() => setBrief(p)}
            className="rounded-full border border-slate-200 px-3 py-1 text-xs text-slate-500 hover:bg-slate-50"
          >
            Use preset
          </button>
        ))}
      </div>

      <button
        type="submit"
        disabled={disabled || brief.trim().length < 10}
        className="mt-4 inline-flex items-center justify-center rounded-lg bg-brand-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-brand-700 disabled:cursor-not-allowed disabled:bg-slate-300"
      >
        {disabled ? "Pipeline running..." : "Generate proposal"}
      </button>
    </form>
  );
}
