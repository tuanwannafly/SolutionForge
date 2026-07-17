"use client";

import { useCallback, useRef, useState } from "react";
import { usePipelineEvents } from "@/lib/usePipelineEvents";
import type { PipelineState } from "@/lib/types";

interface Props {
  children: (props: {
    state: PipelineState;
    start: (brief: string) => void;
    reset: () => void;
  }) => React.ReactNode;
}

export function PipelineRunner({ children }: Props) {
  const [running, setRunning] = useState(false);
  const [state, setState] = useState<PipelineState>({
    brief: "",
    events: [],
    result: null,
    error: null,
  });
  const wsRef = useRef<WebSocket | null>(null);

  const start = useCallback((brief: string) => {
    setRunning(true);
    setState({ brief, events: [], result: null, error: null });

    const wsUrl =
      (process.env.NEXT_PUBLIC_WS_URL || "ws://localhost:8000") +
      "/api/v1/ws/generate-proposal";
    const ws = new WebSocket(wsUrl);
    wsRef.current = ws;

    ws.onopen = () => {
      ws.send(JSON.stringify({ brief }));
    };

    ws.onmessage = (msgEvent) => {
      try {
        const event = JSON.parse(msgEvent.data);
        setState((prev) => ({
          ...prev,
          events: [...prev.events, event],
          result:
            event.node === "pipeline" && event.status === "completed"
              ? event.payload
              : prev.result,
        }));
      } catch (err) {
        console.warn("failed to parse event", err);
      }
    };

    ws.onerror = (err) => {
      console.error("ws error", err);
      setState((prev) => ({ ...prev, error: "WebSocket connection failed" }));
    };

    ws.onclose = () => setRunning(false);
  }, []);

  const reset = useCallback(() => {
    if (wsRef.current) wsRef.current.close();
    setRunning(false);
    setState({ brief: "", events: [], result: null, error: null });
  }, []);

  return <>{children({ state: { ...state, running }, start, reset })}</>;
}
