/**
 * Global research state — survives page navigation.
 * Persists active task ID to localStorage for reconnection.
 */

import { create } from 'zustand';
import {
  cancelResearch,
  createResearch,
  getResearch,
  streamResearch,
  type ResearchType,
  type SSEDoneEvent,
  type SSEProgressEvent,
} from '@/api';
import type { ResearchResult } from '@/hooks/useResearch';

const TASK_KEY = 'deepdive_active_task';

export interface ResearchState {
  // Input state
  query: string;
  researchType: ResearchType;
  model: string;

  // Task state
  taskId: string | null;
  status: 'idle' | 'running' | 'done' | 'error' | 'cancelled';
  currentStage: string | null;
  progressMessages: string[];
  rawSSELog: string[];
  result: ResearchResult | null;
  error: string | null;

  // Actions
  setQuery: (q: string) => void;
  setResearchType: (t: ResearchType) => void;
  setModel: (m: string) => void;
  startResearch: (query: string, type: ResearchType) => Promise<void>;
  stopResearch: () => Promise<void>;
  reconnect: (taskId: string) => Promise<void>;
  reset: () => void;
}

// SSE cleanup ref (outside store to avoid serialization issues)
let sseCleanup: (() => void) | null = null;
let createController: AbortController | null = null;

function resultFromResponse(final: Awaited<ReturnType<typeof getResearch>>): ResearchResult {
  return {
    title: final.query,
    report: final.report ?? '',
    sources: final.sources.map((s, i) => ({
      number: s.citation ?? i + 1,
      title: s.title,
      url: s.url,
    })),
    quality_score: final.quality_score,
    duration_seconds: final.duration_seconds,
  };
}

function formatProgress(e: SSEProgressEvent): string {
  const prefix = e.agent ? `[${e.agent}] ` : '';
  return e.message ? `${prefix}${e.message}` : `${prefix}${e.stage}`;
}

export const useResearchStore = create<ResearchState>((set) => ({
  query: '',
  researchType: 'general',
  model: 'mimo-v2.5-pro',
  taskId: null,
  status: 'idle',
  currentStage: null,
  progressMessages: [],
  rawSSELog: [],
  result: null,
  error: null,

  setQuery: (q) => set({ query: q }),
  setResearchType: (t) => set({ researchType: t }),
  setModel: (m) => set({ model: m }),

  startResearch: async (query: string, type: ResearchType) => {
    // Clean up any existing SSE
    sseCleanup?.();
    sseCleanup = null;
    createController?.abort();
    createController = new AbortController();

    set({
      query,
      researchType: type,
      status: 'running',
      currentStage: 'planning',
      progressMessages: [],
      rawSSELog: [],
      result: null,
      error: null,
    });

    try {
      console.log('[Research] Creating research task...');
      const task = await createResearch({
        query,
        research_type: type,
        model: useResearchStore.getState().model,
        signal: createController.signal,
      });
      createController = null;

      if (useResearchStore.getState().status !== 'running') {
        await cancelResearch(task.id);
        return;
      }

      console.log('[Research] Task created:', task.id);
      set({ taskId: task.id, rawSSELog: [`[API] 任务已创建: ${task.id}`] });
      localStorage.setItem(TASK_KEY, task.id);

      const cleanup = streamResearch(task.id, {
        onProgress(e: SSEProgressEvent) {
          const message = formatProgress(e);
          const raw = `[${e.stage}] ${e.message || '(no message)'}`;
          console.log('SSE progress:', e);
          set((s) => ({
            currentStage: e.stage,
            progressMessages: [...s.progressMessages, message],
            rawSSELog: [...s.rawSSELog, raw],
          }));
        },
        async onDone(e: SSEDoneEvent) {
          console.log('[SSE] onDone triggered');
          if (e.status === 'cancelled') {
            set((s) => ({
              status: 'cancelled',
              currentStage: null,
              progressMessages: [...s.progressMessages, '研究已停止'],
              rawSSELog: [...s.rawSSELog, '[CANCELLED] 研究已停止'],
            }));
            localStorage.removeItem(TASK_KEY);
            sseCleanup = null;
            return;
          }

          set((s) => ({ rawSSELog: [...s.rawSSELog, '[DONE] 研究完成'] }));
          try {
            const final = await getResearch(task.id);
            const result = resultFromResponse(final);
            set({ status: 'done', result, currentStage: null });
          } catch (err: any) {
            set({ status: 'error', error: err.message, currentStage: null });
          }
          localStorage.removeItem(TASK_KEY);
          sseCleanup = null;
        },
        onError(e) {
          console.log('[SSE] onError triggered:', e);
          set((s) => ({
            status: 'error',
            error: e.error || '研究任务失败',
            currentStage: null,
            rawSSELog: [...s.rawSSELog, `[ERROR] ${e.error || '未知错误'}`],
          }));
          localStorage.removeItem(TASK_KEY);
          sseCleanup = null;
        },
        onMessage(raw) {
          set((s) => ({
            progressMessages: raw ? [...s.progressMessages, raw] : s.progressMessages,
            rawSSELog: raw ? [...s.rawSSELog, raw] : s.rawSSELog,
          }));
        },
      });
      sseCleanup = cleanup;
    } catch (err: any) {
      if (err.name === 'AbortError') {
        createController = null;
        return;
      }
      createController = null;
      console.error('[Research] Error:', err);
      set((s) => ({
        status: 'error',
        error: err.message,
        currentStage: null,
        rawSSELog: [...s.rawSSELog, `[ERROR] ${err.message}`],
      }));
      localStorage.removeItem(TASK_KEY);
    }
  },

  stopResearch: async () => {
    const taskId = useResearchStore.getState().taskId;
    createController?.abort();
    createController = null;

    sseCleanup?.();
    sseCleanup = null;
    localStorage.removeItem(TASK_KEY);

    set((s) => ({
      status: 'cancelled',
      currentStage: null,
      progressMessages: [...s.progressMessages, '研究已停止'],
      rawSSELog: [...s.rawSSELog, '[CANCEL] 已请求停止研究任务'],
      error: null,
    }));

    if (!taskId) return;

    try {
      await cancelResearch(taskId);
    } catch (err: any) {
      set((s) => ({
        status: 'error',
        error: err.message,
        rawSSELog: [...s.rawSSELog, `[ERROR] 停止失败: ${err.message}`],
      }));
    }
  },

  reconnect: async (taskId: string) => {
    // Check if task is already completed
    try {
      const task = await getResearch(taskId);

      if (task.status === 'completed') {
        // Already done — show result directly
        const result = resultFromResponse(task);
        set({
          taskId,
          query: task.query,
          status: 'done',
          result,
          currentStage: null,
        });
        localStorage.removeItem(TASK_KEY);
        return;
      }

      if (task.status === 'cancelled') {
        set({
          taskId,
          query: task.query,
          status: 'cancelled',
          currentStage: null,
          progressMessages: ['研究已停止'],
          error: null,
        });
        localStorage.removeItem(TASK_KEY);
        return;
      }

      if (task.status === 'failed') {
        set({
          taskId,
          query: task.query,
          status: 'error',
          error: '任务已失败',
          currentStage: null,
        });
        localStorage.removeItem(TASK_KEY);
        return;
      }

      // Still running — reconnect SSE
      set({
        taskId,
        query: task.query,
        status: 'running',
        currentStage: task.status === 'pending' ? 'planning' : task.status,
        progressMessages: [],
        error: null,
      });

      const cleanup = streamResearch(taskId, {
        onProgress(e: SSEProgressEvent) {
          const message = formatProgress(e);
          const raw = `[${e.stage}] ${e.message || '(no message)'}`;
          console.log('SSE progress (reconnect):', e);
          set((s) => ({
            currentStage: e.stage,
            progressMessages: [...s.progressMessages, message],
            rawSSELog: [...s.rawSSELog, raw],
          }));
        },
        async onDone(e: SSEDoneEvent) {
          if (e.status === 'cancelled') {
            set((s) => ({
              status: 'cancelled',
              currentStage: null,
              progressMessages: [...s.progressMessages, '研究已停止'],
              rawSSELog: [...s.rawSSELog, '[CANCELLED] 研究已停止'],
            }));
            localStorage.removeItem(TASK_KEY);
            sseCleanup = null;
            return;
          }

          try {
            const final = await getResearch(taskId);
            const result = resultFromResponse(final);
            set({ status: 'done', result, currentStage: null });
          } catch (err: any) {
            set({ status: 'error', error: err.message, currentStage: null });
          }
          localStorage.removeItem(TASK_KEY);
          sseCleanup = null;
        },
        onError(e) {
          set({
            status: 'error',
            error: e.error || '研究任务失败',
            currentStage: null,
          });
          localStorage.removeItem(TASK_KEY);
          sseCleanup = null;
        },
        onMessage(raw) {
          set((s) => ({
            progressMessages: raw ? [...s.progressMessages, raw] : s.progressMessages,
            rawSSELog: raw ? [...s.rawSSELog, raw] : s.rawSSELog,
          }));
        },
      });
      sseCleanup = cleanup;
    } catch {
      // Task not found or network error — clear stale state
      localStorage.removeItem(TASK_KEY);
      set({ status: 'idle', taskId: null });
    }
  },

  reset: () => {
    createController?.abort();
    createController = null;
    sseCleanup?.();
    sseCleanup = null;
    localStorage.removeItem(TASK_KEY);
    set({
      query: '',
      researchType: 'general',
      taskId: null,
      status: 'idle',
      currentStage: null,
      progressMessages: [],
      rawSSELog: [],
      result: null,
      error: null,
    });
  },
}));

/**
 * On app mount, check for an active task and reconnect.
 */
export function initResearchReconnect() {
  const taskId = localStorage.getItem(TASK_KEY);
  if (taskId) {
    useResearchStore.getState().reconnect(taskId);
  }
}
