export interface PipelineState {
  brief: string;
  running: boolean;
  events: AgentEvent[];
  result: PipelineResult | null;
  sessionId?: string;
  error: string | null;
}

export interface AgentEvent {
  session_id: string;
  node: string;
  status: "started" | "completed" | "error" | "skipped";
  progress: number;
  payload?: unknown;
  timestamp?: string;
}

export interface PipelineResult {
  requirement?: any;
  architecture?: any;
  cost?: any;
  diagram?: any;
  proposal_markdown?: string;
}

export interface SessionListItem {
  id: string;
  brief_excerpt: string;
  created_at: string | null;
  status: string;
}
