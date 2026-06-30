/**
 * DeepDive API client — typed wrapper for all backend endpoints.
 */

const BASE = '/api';

// ─── Types ───

export type ResearchDepth = 'quick' | 'standard' | 'deep';
export type ResearchType = 'general' | 'paper' | 'tech_stack' | 'market';
export type ResearchStatus =
  | 'pending'
  | 'planning'
  | 'searching'
  | 'synthesizing'
  | 'evaluating'
  | 'completed'
  | 'failed'
  | 'cancelled';

export interface ResearchResponse {
  id: string;
  query: string;
  status: ResearchStatus;
  report: string | null;
  sources: { title: string; url: string; citation: number }[];
  quality_score: number | null;
  cost: { total_tokens: number; prompt_tokens: number; completion_tokens: number; estimated_cost: number };
  model: string;
  depth: ResearchDepth;
  template_id: string | null;
  selected_agents: string[];
  created_at: string;
  completed_at: string | null;
  duration_seconds: number | null;
}

export interface ResearchListItem {
  id: string;
  query: string;
  status: ResearchStatus;
  quality_score: number | null;
  model: string;
  created_at: string;
  duration_seconds: number | null;
}

export interface ModelInfo {
  id: string;
  name: string;
  provider: string;
  is_default: boolean;
}

export interface ModelListResponse {
  models: ModelInfo[];
  current: string;
}

export interface AgentConfig {
  id: string;
  name: string;
  description: string;
  system_prompt: string;
  tools: string[];
  keywords: string[];
  is_active: boolean;
  created_at?: string | null;
  updated_at?: string | null;
}

export interface ResearchTemplate {
  id: string;
  name: string;
  description: string | null;
  agents: string[];
  system_prompt: string | null;
  workflow: Record<string, unknown>;
  is_active: boolean;
  agent_details: AgentConfig[];
  tools: string[];
  created_at?: string | null;
  updated_at?: string | null;
}

export interface RouteAgentsResponse {
  template_id: string;
  selected_agents: string[];
  agent_details: AgentConfig[];
  tools: string[];
}

// ─── Helpers ───

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...init,
  });
  if (!res.ok) {
    const body = await res.text();
    throw new Error(`API ${res.status}: ${body}`);
  }
  // 204 No Content
  if (res.status === 204) return undefined as T;
  return res.json();
}

// ─── Agents ───

export async function listAgents(activeOnly = true): Promise<AgentConfig[]> {
  return request(`/agents?active_only=${activeOnly}`);
}

// ─── Research ───

export async function createResearch(opts: {
  query: string;
  model?: string;
  depth?: ResearchDepth;
  research_type?: ResearchType;
  template_id?: string;
  signal?: AbortSignal;
}): Promise<ResearchResponse> {
  return request('/research/chatmodel', {
    method: 'POST',
    signal: opts.signal,
    body: JSON.stringify({
      query: opts.query,
      model: opts.model ?? null,
      depth: opts.depth ?? 'standard',
      research_type: opts.research_type ?? 'general',
      template_id: opts.template_id ?? opts.research_type ?? 'general',
    }),
  });
}

export async function getResearch(taskId: string): Promise<ResearchResponse> {
  return request(`/research/${taskId}`);
}

export async function listResearch(limit = 20, offset = 0): Promise<ResearchListItem[]> {
  return request(`/research?limit=${limit}&offset=${offset}`);
}

export async function deleteResearch(taskId: string): Promise<void> {
  return request(`/research/${taskId}`, { method: 'DELETE' });
}

export async function cancelResearch(taskId: string): Promise<ResearchResponse> {
  return request(`/research/${taskId}/cancel`, { method: 'POST' });
}

export async function listTemplates(): Promise<ResearchTemplate[]> {
  return request('/templates');
}

export async function routeTemplateAgents(templateId: string, query: string): Promise<RouteAgentsResponse> {
  return request(`/templates/${templateId}/route`, {
    method: 'POST',
    body: JSON.stringify({ query }),
  });
}

// ─── SSE stream ───

export interface SSEProgressEvent {
  stage: string;
  message: string;
  agent?: string;
  agent_name?: string;
  progress?: number;
}

export interface SSEDoneEvent {
  id: string;
  status: ResearchStatus;
  quality_score?: number;
}

export interface SSEErrorEvent {
  error: string;
  detail?: string;
}

export type SSEEvent =
  | { type: 'progress'; data: SSEProgressEvent }
  | { type: 'done'; data: SSEDoneEvent }
  | { type: 'error'; data: SSEErrorEvent }
  | { type: 'message'; data: string };

function parseLegacySSE(raw: string): { type: string; data: string } | null {
  const eventMatch = raw.match(/^event:\s*(\w+)/m);
  const data = raw
    .split(/\r?\n/)
    .filter((line) => line.startsWith('data:'))
    .map((line) => line.replace(/^data:\s?/, ''))
    .join('\n');

  if (!eventMatch && !data) return null;
  return {
    type: eventMatch?.[1] ?? 'message',
    data: data || raw,
  };
}

function parseJSON<T>(raw: string): T | null {
  try {
    return JSON.parse(raw) as T;
  } catch {
    return null;
  }
}

/**
 * Connect to the SSE stream for a research task.
 * Returns a cleanup function to close the connection.
 */
export function streamResearch(
  taskId: string,
  handlers: {
    onProgress?: (e: SSEProgressEvent) => void;
    onDone?: (e: SSEDoneEvent) => void;
    onError?: (e: SSEErrorEvent) => void;
    onMessage?: (raw: string) => void;
  },
): () => void {
  const url = `${BASE}/research/${taskId}/stream`;
  console.log('[SSE] Connecting to:', url);
  const es = new EventSource(url);

  const dispatch = (type: string, raw: string) => {
    const legacy = parseLegacySSE(raw);
    const eventType = legacy?.type ?? type;
    const data = legacy?.data ?? raw;

    if (eventType === 'progress') {
      const parsed = parseJSON<SSEProgressEvent>(data);
      if (parsed) {
        handlers.onProgress?.(parsed);
      } else {
        handlers.onMessage?.(data);
      }
      return;
    }

    if (eventType === 'done') {
      const parsed = parseJSON<SSEDoneEvent>(data);
      if (parsed) {
        handlers.onDone?.(parsed);
      } else {
        handlers.onMessage?.(data);
      }
      es.close();
      return;
    }

    if (eventType === 'error') {
      const parsed = parseJSON<SSEErrorEvent>(data);
      if (parsed) {
        handlers.onError?.(parsed);
      } else {
        handlers.onMessage?.(data);
      }
      es.close();
      return;
    }

    const parsedProgress = parseJSON<SSEProgressEvent>(data);
    if (parsedProgress?.stage && parsedProgress.message !== undefined) {
      handlers.onProgress?.(parsedProgress);
    } else {
      handlers.onMessage?.(data);
    }
  };

  es.onopen = () => {
    console.log('[SSE] Connection opened, readyState:', es.readyState);
  };

  // 后端发送的是命名事件: event: progress / done / error
  // 必须用 addEventListener 监听，onmessage 只接收无 event 字段的默认事件

  es.addEventListener('progress', (ev: MessageEvent) => {
    console.log('[SSE] progress event:', ev.data);
    dispatch('progress', ev.data);
  });

  es.addEventListener('done', (ev: MessageEvent) => {
    console.log('[SSE] done event:', ev.data);
    dispatch('done', ev.data);
  });

  es.addEventListener('error', (ev: MessageEvent) => {
    console.log('[SSE] named error event:', ev.data);
    if ('data' in ev && ev.data) {
      dispatch('error', ev.data);
    }
  });

  es.onmessage = (ev) => {
    console.log('[SSE] message event:', ev.data);
    dispatch('message', ev.data);
  };

  // 连接级错误（网络断开等）— 不主动关闭，让 EventSource 自动重连
  es.onerror = (ev) => {
    console.error('[SSE] Connection error, readyState:', es.readyState, ev);
    // readyState 0 = connecting, will auto-retry
    // readyState 2 = closed, no more retries
    if (es.readyState === 2) {
      console.error('[SSE] Connection permanently closed');
    }
  };

  return () => es.close();
}

// ─── Models ───

export async function listModels(): Promise<ModelListResponse> {
  return request('/models');
}
