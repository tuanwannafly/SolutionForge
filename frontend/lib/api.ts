"use client";

const API_BASE =
  (typeof process !== "undefined" && process.env.NEXT_PUBLIC_API_URL) ||
  "http://localhost:8000";

export async function fetchSessions(): Promise<{ items: any[]; degraded?: boolean }> {
  const r = await fetch(`${API_BASE}/api/v1/sessions`);
  if (!r.ok) throw new Error(`sessions fetch failed: ${r.status}`);
  return r.json();
}

export async function fetchSessionMarkdown(id: string): Promise<string> {
  const r = await fetch(`${API_BASE}/api/v1/sessions/${id}/markdown`);
  if (!r.ok) throw new Error(`markdown fetch failed: ${r.status}`);
  return r.text();
}

export async function fetchSessionPdf(id: string): Promise<Blob> {
  const r = await fetch(`${API_BASE}/api/v1/sessions/${id}/pdf`);
  if (!r.ok) throw new Error(`pdf fetch failed: ${r.status}`);
  return r.blob();
}

export async function ping(): Promise<boolean> {
  try {
    const r = await fetch(`${API_BASE}/api/v1/ping`, { cache: "no-store" });
    return r.ok;
  } catch {
    return false;
  }
}

export async function deepHealth(): Promise<{ ok: boolean; body?: any }> {
  try {
    const r = await fetch(`${API_BASE}/health/deep`, { cache: "no-store" });
    const body = await r.json();
    return { ok: r.ok, body };
  } catch (err) {
    return { ok: false, body: { error: String(err) } };
  }
}

export async function downloadMarkdown(sessionId: string) {
  const md = await fetchSessionMarkdown(sessionId);
  const blob = new Blob([md], { type: "text/markdown;charset=utf-8" });
  triggerDownload(blob, `solutionforge-${sessionId.slice(0, 8)}.md`);
}

export async function downloadPdf(sessionId: string) {
  const blob = await fetchSessionPdf(sessionId);
  triggerDownload(blob, `solutionforge-${sessionId.slice(0, 8)}.pdf`);
}

export async function downloadDiagramSvg() {
  const svgEl = document.querySelector(".mermaid-container svg") as SVGSVGElement | null;
  if (!svgEl) return;
  const blob = new Blob([svgEl.outerHTML], { type: "image/svg+xml;charset=utf-8" });
  triggerDownload(blob, `solutionforge-architecture-${Date.now()}.svg`);
}

function triggerDownload(blob: Blob, filename: string) {
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  setTimeout(() => URL.revokeObjectURL(url), 1500);
}
