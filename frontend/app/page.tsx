import { BriefForm } from "@/components/BriefForm";
import { ProgressTimeline } from "@/components/ProgressTimeline";
import { ResultsView } from "@/components/ResultsView";
import { PipelineRunner } from "@/components/PipelineRunner";
import { SessionList } from "@/components/SessionList";
import { BackendStatusPill } from "@/components/BackendStatusPill";

export default function HomePage() {
  return (
    <main className="mx-auto max-w-5xl px-6 py-10">
      <header className="mb-10 flex items-start justify-between">
        <div>
          <h1 className="text-4xl font-bold tracking-tight text-brand-700">
            SolutionForge
          </h1>
          <p className="mt-2 max-w-2xl text-base text-slate-500">
            AI Multi-Agent Cloud Solution Architect Copilot. Drop a customer
            brief and watch each agent in the pipeline stream its contribution
            back to you.
          </p>
        </div>
        <BackendStatusPill />
      </header>

      <PipelineRunner>
        {({ state, start, reset }) => (
          <div className="space-y-8">
            <BriefForm onSubmit={(brief) => start(brief)} disabled={state.running} />
            <ProgressTimeline state={state} onReset={reset} />
            <ResultsView state={state} />
            <SessionList refreshSignal={state.events.length} />
          </div>
        )}
      </PipelineRunner>

      <footer className="mt-16 border-t border-slate-200 pt-6 text-xs text-slate-400">
        SolutionForge -- portfolio project. See ARCHITECTURE.md for the
        pipeline topology and AI_USAGE.md for the agent / human split.
      </footer>
    </main>
  );
}
