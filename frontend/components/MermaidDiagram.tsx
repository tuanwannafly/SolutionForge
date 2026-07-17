"use client";

import { useEffect, useState } from "react";

interface Props {
  source: string;
}

export default function MermaidDiagram({ source }: Props) {
  const [svg, setSvg] = useState<string>("");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const mermaid = (await import("mermaid")).default;
        mermaid.initialize({ startOnLoad: false, theme: "neutral", securityLevel: "loose" });
        const id = `mermaid-${Math.random().toString(36).slice(2)}`;
        const { svg: rendered } = await mermaid.render(id, source);
        if (!cancelled) setSvg(rendered);
      } catch (err) {
        if (!cancelled) setError(String(err));
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [source]);

  if (error) {
    return (
      <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-xs text-red-700">
        Failed to render Mermaid: {error}
      </div>
    );
  }
  return (
    <div
      className="mermaid-container mt-3 overflow-auto rounded-lg border border-slate-100 bg-slate-50 p-3"
      dangerouslySetInnerHTML={{ __html: svg }}
    />
  );
}
