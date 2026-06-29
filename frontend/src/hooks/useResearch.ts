import { useState, useCallback, useRef } from 'react';
import {
  createResearch,
  getResearch,
  streamResearch,
  type ResearchResponse,
  type ResearchStatus,
  type ResearchDepth,
  type SSEProgressEvent,
} from '@/api';

// ─── Step mapping: backend SSE stages → frontend step IDs ───

export type StepId = 'plan' | 'delegate' | 'search' | 'think' | 'synthesize' | 'report';

export interface ResearchStep {
  id: StepId;
  label: string;
  description: string;
}

export const steps: ResearchStep[] = [
  { id: 'plan', label: 'Plan', description: '' },
  { id: 'delegate', label: 'Delegate', description: '' },
  { id: 'search', label: 'Search', description: '' },
  { id: 'think', label: 'Think', description: '' },
  { id: 'synthesize', label: 'Synthesize', description: '' },
  { id: 'report', label: 'Report', description: '' },
];

/** Map backend SSE stage string → frontend StepId */
function stageToStepId(stage: string): StepId | null {
  const map: Record<string, StepId> = {
    planning: 'plan',
    delegate: 'delegate',
    searching: 'search',
    think: 'think',
    synthesizing: 'synthesize',
    evaluating: 'synthesize',
    report: 'report',
  };
  return map[stage] ?? null;
}

/** Map backend status → completed frontend steps */
function statusToCompletedSteps(status: ResearchStatus): StepId[] {
  const order: StepId[] = ['plan', 'delegate', 'search', 'think', 'synthesize', 'report'];
  const statusIndex: Record<string, number> = {
    pending: -1,
    planning: 0,
    searching: 2,
    synthesizing: 4,
    evaluating: 4,
    completed: 6,
    failed: -1,
  };
  const idx = statusIndex[status] ?? -1;
  return order.slice(0, idx);
}

// ─── Result type ───

export interface ResearchResult {
  title: string;
  report: string;         // raw markdown
  sources: { number: number; title: string; url: string }[];
  quality_score: number | null;
  duration_seconds: number | null;
}

function responseToResult(res: ResearchResponse): ResearchResult {
  return {
    title: res.query,
    report: res.report ?? '',
    sources: res.sources.map((s, i) => ({
      number: s.citation ?? i + 1,
      title: s.title,
      url: s.url,
    })),
    quality_score: res.quality_score,
    duration_seconds: res.duration_seconds,
  };
}

// ─── Hook ───

export function useResearch() {
  const [query, setQuery] = useState('');
  const [running, setRunning] = useState(false);
  const [taskId, setTaskId] = useState<string | null>(null);
  const [currentStep, setCurrentStep] = useState<StepId | null>(null);
  const [completedSteps, setCompletedSteps] = useState<StepId[]>([]);
  const [progressMessages, setProgressMessages] = useState<string[]>([]);
  const [result, setResult] = useState<ResearchResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const cleanupRef = useRef<(() => void) | null>(null);

  const runResearch = useCallback(async (input: string, depth?: ResearchDepth) => {
    setQuery(input);
    setRunning(true);
    setResult(null);
    setCompletedSteps([]);
    setProgressMessages([]);
    setError(null);
    setCurrentStep('plan');

    try {
      // 1. Submit research task
      const task = await createResearch({ query: input, depth });
      setTaskId(task.id);

      // 2. Connect to SSE stream for progress
      const cleanup = streamResearch(task.id, {
        onProgress(e: SSEProgressEvent) {
          const stepId = stageToStepId(e.stage);
          if (stepId) setCurrentStep(stepId);
          if (e.message) {
            setProgressMessages((prev) => [...prev.slice(-50), e.message]);
          }
        },
        async onDone() {
          // Fetch final result
          try {
            const final = await getResearch(task.id);
            setResult(responseToResult(final));
            setCompletedSteps(statusToCompletedSteps('completed'));
          } catch (err: any) {
            setError(err.message);
          }
          setCurrentStep(null);
          setRunning(false);
          cleanupRef.current = null;
        },
        onError(e) {
          setError(e.error || 'Research failed');
          setCurrentStep(null);
          setRunning(false);
          cleanupRef.current = null;
        },
      });
      cleanupRef.current = cleanup;
    } catch (err: any) {
      setError(err.message);
      setCurrentStep(null);
      setRunning(false);
    }
  }, []);

  const reset = useCallback(() => {
    cleanupRef.current?.();
    cleanupRef.current = null;
    setQuery('');
    setRunning(false);
    setTaskId(null);
    setCurrentStep(null);
    setCompletedSteps([]);
    setProgressMessages([]);
    setResult(null);
    setError(null);
  }, []);

  return {
    query,
    setQuery,
    running,
    taskId,
    currentStep,
    completedSteps,
    progressMessages,
    result,
    error,
    runResearch,
    reset,
    steps,
  };
}
