import { useRef, useEffect, useState } from 'react';
import {
  Search,
  BookOpen,
  Cpu,
  TrendingUp,
  Globe,
  Loader2,
  CheckCircle2,
  AlertCircle,
  RotateCcw,
  Square,
  ChevronRight,
  ChevronDown,
  Sparkles,
  Wrench,
} from 'lucide-react';
import { cn } from '@/lib/utils';
import { useResearchStore } from '@/store/research';
import type { ResearchType } from '@/api';
import AgentStatusPanel from '@/components/AgentStatusPanel';
import ReportView from '@/components/ReportView';

// ─── Available models ───

const MODELS = [
  { id: 'mimo-v2.5-pro', name: 'MiMo v2.5 Pro', tag: '默认' },
  { id: 'mimo-v2.5', name: 'MiMo v2.5' },
  { id: 'mimo-v2.5-asr', name: 'MiMo v2.5 ASR' },
  { id: 'mimo-v2.5-tts-voiceclone', name: 'MiMo v2.5 TTS VoiceClone' },
  { id: 'mimo-v2.5-tts-voicedesign', name: 'MiMo v2.5 TTS VoiceDesign' },
  { id: 'mimo-v2.5-tts', name: 'MiMo v2.5 TTS' },
  { id: 'mimo-v2-pro', name: 'MiMo v2 Pro' },
  { id: 'mimo-v2-omni', name: 'MiMo v2 Omni' },
  { id: 'mimo-v2-tts', name: 'MiMo v2 TTS' },
];

// ─── Research type configs ───

const TYPE_STYLE: Record<ResearchType, {
  icon: typeof Globe;
  color: string;
  bgColor: string;
  borderColor: string;
}> = {
  general: {
    icon: Globe,
    color: 'text-accent-green',
    bgColor: 'bg-accent-green/10',
    borderColor: 'border-accent-green/30',
  },
  paper: {
    icon: BookOpen,
    color: 'text-blue-500',
    bgColor: 'bg-blue-500/10',
    borderColor: 'border-blue-500/30',
  },
  tech_stack: {
    icon: Cpu,
    color: 'text-violet-500',
    bgColor: 'bg-violet-500/10',
    borderColor: 'border-violet-500/30',
  },
  market: {
    icon: TrendingUp,
    color: 'text-amber-500',
    bgColor: 'bg-amber-500/10',
    borderColor: 'border-amber-500/30',
  },
};

const STAGE_LABELS: Record<string, string> = {
  pending: '等待中',
  planning: '制定计划',
  searching: '搜索信息',
  synthesizing: '整合分析',
  evaluating: '评估结果',
  report: '生成报告',
};

// ─── Component ───

export default function ResearchPage() {
  const {
    query,
    researchType,
    templateId,
    model,
    templates,
    selectedTeam,
    selectedTools,
    taskId,
    status,
    currentStage,
    progressMessages,
    agentStatuses,
    result,
    error,
    setQuery,
    setResearchType,
    setModel,
    loadTemplates,
    previewTeam,
    startResearch,
    stopResearch,
    reset,
  } = useResearchStore();

  const messagesEndRef = useRef<HTMLDivElement>(null);
  const previewTimerRef = useRef<number | null>(null);
  const [progressCollapsed, setProgressCollapsed] = useState(false);
  const running = status === 'running';
  const done = status === 'done';
  const cancelled = status === 'cancelled';

  useEffect(() => {
    loadTemplates().catch(() => {});
  }, [loadTemplates]);

  useEffect(() => {
    return () => {
      if (previewTimerRef.current) window.clearTimeout(previewTimerRef.current);
    };
  }, []);

  // Auto-scroll progress messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [progressMessages]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim() || running) return;
    startResearch(query.trim(), researchType, templateId);
  };

  const selectedTemplate = templates.find((t) => t.id === templateId);
  const selectedStyle = TYPE_STYLE[researchType] ?? TYPE_STYLE.general;
  const SelectedIcon = selectedStyle.icon;

  const handleQueryChange = (value: string) => {
    setQuery(value);
    if (previewTimerRef.current) window.clearTimeout(previewTimerRef.current);
    previewTimerRef.current = window.setTimeout(() => {
      previewTeam(value, templateId);
    }, 300);
  };

  const handleTypeChange = (id: string) => {
    const type = (id in TYPE_STYLE ? id : 'general') as ResearchType;
    setResearchType(type, id);
    previewTeam(query, id);
  };

  return (
    <div className="mx-auto max-w-4xl space-y-8">
      {/* Header */}
      <div>
        <h2 className="font-display text-2xl font-bold text-ink-primary md:text-3xl">
          开始研究
        </h2>
        <p className="mt-2 text-ink-secondary">
          输入你的问题，选择研究类型，AI 将为你进行深度调研
        </p>
      </div>

      {/* Research type selector */}
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        {templates.map((template) => {
          const templateType = (template.id in TYPE_STYLE ? template.id : 'general') as ResearchType;
          const style = TYPE_STYLE[templateType] ?? TYPE_STYLE.general;
          const Icon = style.icon;
          const active = templateId === template.id;
          return (
            <button
              key={template.id}
              onClick={() => handleTypeChange(template.id)}
              disabled={running}
              className={cn(
                'group relative flex flex-col items-start gap-2 rounded-xl border p-4 text-left transition-all',
                active
                  ? `${style.borderColor} ${style.bgColor} shadow-sm`
                  : 'border-fresh-border bg-fresh-surface hover:border-fresh-border/80 hover:shadow-sm',
                running && 'cursor-not-allowed opacity-60',
              )}
            >
              <div
                className={cn(
                  'flex h-9 w-9 items-center justify-center rounded-lg transition-colors',
                  active ? style.bgColor : 'bg-fresh-subtle',
                )}
              >
                <Icon
                  className={cn(
                    'h-4.5 w-4.5',
                    active ? style.color : 'text-ink-muted',
                  )}
                />
              </div>
              <div>
                <p
                  className={cn(
                    'text-sm font-semibold',
                    active ? 'text-ink-primary' : 'text-ink-secondary',
                  )}
                >
                  {template.name}
                </p>
                <p className="mt-0.5 text-xs text-ink-muted leading-snug">
                  {template.description}
                </p>
              </div>
              {active && (
                <div className={cn('absolute right-3 top-3', style.color)}>
                  <CheckCircle2 className="h-4 w-4" />
                </div>
              )}
            </button>
          );
        })}
      </div>

      {/* Dynamic team preview */}
      <div className="rounded-2xl border border-fresh-border bg-fresh-surface p-5 shadow-sm">
        <div className="mb-4 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <SelectedIcon className={cn('h-4 w-4', selectedStyle.color)} />
            <h3 className="text-sm font-semibold text-ink-primary">
              {selectedTemplate?.name ?? '研究团队'}
            </h3>
          </div>
          <span className="rounded-full bg-fresh-subtle px-2.5 py-1 text-xs text-ink-muted">
            {selectedTeam.length} agents
          </span>
        </div>
        <div className="grid gap-3 md:grid-cols-2">
          {selectedTeam.map((agent) => (
            <div key={agent.id} className="rounded-xl border border-fresh-border bg-fresh-subtle p-3">
              <div className="flex items-center gap-2">
                <div className={cn('flex h-8 w-8 items-center justify-center rounded-lg text-sm font-bold', selectedStyle.bgColor, selectedStyle.color)}>
                  {agent.name.slice(0, 1)}
                </div>
                <div className="min-w-0">
                  <p className="truncate text-sm font-semibold text-ink-primary">{agent.name}</p>
                  <p className="truncate text-xs text-ink-muted">{agent.id}</p>
                </div>
              </div>
              <p className="mt-2 max-h-10 overflow-hidden text-xs leading-relaxed text-ink-secondary">
                {agent.description}
              </p>
            </div>
          ))}
        </div>
        {selectedTools.length > 0 && (
          <div className="mt-4 flex flex-wrap items-center gap-2">
            <Wrench className="h-3.5 w-3.5 text-ink-muted" />
            {selectedTools.map((tool) => (
              <span key={tool} className="rounded-md bg-fresh-subtle px-2 py-1 font-mono text-xs text-ink-muted">
                {tool}
              </span>
            ))}
          </div>
        )}
      </div>

      {/* Model selector */}
      <div className="flex items-center gap-3">
        <div className="flex items-center gap-2 text-sm text-ink-secondary">
          <Sparkles className="h-4 w-4 text-accent-green" />
          <span className="font-medium">模型</span>
        </div>
        <div className="relative">
          <select
            value={model}
            onChange={(e) => setModel(e.target.value)}
            disabled={running}
            className={cn(
              'appearance-none rounded-lg border border-fresh-border bg-fresh-surface py-2 pl-3 pr-8 text-sm text-ink-primary',
              'focus:border-accent-green/40 focus:outline-none focus:ring-2 focus:ring-accent-green/20',
              'transition-all hover:border-fresh-border/80',
              running && 'cursor-not-allowed opacity-60',
            )}
          >
            {MODELS.map((m) => (
              <option key={m.id} value={m.id}>
                {m.name}{m.tag ? ` (${m.tag})` : ''}
              </option>
            ))}
          </select>
          <ChevronDown className="pointer-events-none absolute right-2 top-1/2 h-4 w-4 -translate-y-1/2 text-ink-muted" />
        </div>
      </div>

      {/* Input form */}
      <form onSubmit={handleSubmit}>
        <div className="flex flex-col gap-3 rounded-2xl border border-fresh-border bg-fresh-surface p-2 shadow-sm sm:flex-row">
          <input
            type="text"
            value={query}
            onChange={(e) => handleQueryChange(e.target.value)}
            placeholder={
              researchType === 'paper'
                ? '例如：大语言模型在教育领域的应用研究综述'
                : researchType === 'tech_stack'
      ? '例如：2024年最好的React状态管理方案是什么？'
                : researchType === 'market'
                ? '例如：中国新能源汽车市场2025年发展趋势'
                : '输入你想研究的问题...'
            }
            className="flex-1 rounded-xl bg-transparent px-4 py-3 text-ink-primary placeholder:text-ink-muted focus:outline-none focus:ring-2 focus:ring-accent-green/25"
            disabled={running}
          />
          <button
            type="submit"
            disabled={running || !query.trim()}
            className="inline-flex items-center justify-center gap-2 rounded-xl bg-accent-green px-6 py-3 font-semibold text-white transition-all hover:bg-accent-leaf disabled:cursor-not-allowed disabled:opacity-50"
          >
            {running ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                研究中...
              </>
            ) : (
              <>
                开始研究
                <Search className="h-4 w-4" />
              </>
            )}
          </button>
          {running && (
            <button
              type="button"
              onClick={stopResearch}
              className="inline-flex items-center justify-center gap-2 rounded-xl border border-red-200 bg-red-50 px-5 py-3 font-semibold text-red-600 transition-all hover:bg-red-100"
            >
              <Square className="h-4 w-4 fill-current" />
              停止
            </button>
          )}
        </div>
      </form>

      {/* Error */}
      {error && (
        <div className="flex items-start gap-3 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
          <div className="flex-1">
            <p className="font-semibold">研究失败</p>
            <p className="mt-1 text-red-600">{error}</p>
            <button
              onClick={reset}
              className="mt-3 inline-flex items-center gap-1.5 text-sm font-medium text-red-700 hover:text-red-900"
            >
              <RotateCcw className="h-3.5 w-3.5" />
              重新开始
            </button>
          </div>
        </div>
      )}

      {/* Progress area */}
      {(running || progressMessages.length > 0) && (
        <div className="rounded-2xl border border-fresh-border bg-fresh-surface p-6 shadow-sm">
          <div className="mb-4 flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className={cn('flex h-8 w-8 items-center justify-center rounded-lg', selectedStyle.bgColor)}>
                <SelectedIcon className={cn('h-4 w-4', selectedStyle.color)} />
              </div>
              <div>
                <p className="text-sm font-semibold text-ink-primary">{selectedTemplate?.name ?? templateId}</p>
                <p className="text-xs text-ink-muted">{query}</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              {taskId && (
                <span className="rounded-full bg-fresh-subtle px-2.5 py-1 font-mono text-xs text-ink-muted">
                  #{taskId}
                </span>
              )}
              {(done || cancelled) && (
                <button
                  onClick={() => setProgressCollapsed(!progressCollapsed)}
                  className="flex items-center gap-1 rounded-md px-2 py-1 text-xs text-ink-muted hover:bg-fresh-subtle"
                >
                  {progressCollapsed ? '展开' : '收起'}
                  <ChevronDown className={cn('h-3 w-3 transition-transform', progressCollapsed && '-rotate-90')} />
                </button>
              )}
            </div>
          </div>

          {/* Current stage (only while running) */}
          {running && currentStage && (
            <div className="mb-4 flex items-center gap-2 rounded-lg bg-accent-green/5 px-4 py-2.5">
              <Loader2 className="h-4 w-4 animate-spin text-accent-green" />
              <span className="text-sm font-medium text-accent-green">
                {STAGE_LABELS[currentStage] || currentStage}
              </span>
            </div>
          )}

          {/* Progress messages */}
          {!progressCollapsed && (
            <div className="max-h-64 space-y-1.5 overflow-y-auto rounded-xl bg-fresh-subtle p-4">
              {progressMessages.length === 0 && running && (
                <div className="flex items-start gap-2 text-sm">
                  <ChevronRight className="mt-0.5 h-3.5 w-3.5 shrink-0 text-accent-green" />
                  <p className="leading-relaxed text-ink-secondary">正在连接实时进度...</p>
                </div>
              )}
              {progressMessages.map((msg, i) => (
                <div key={i} className="flex items-start gap-2 text-sm">
                  <ChevronRight className="mt-0.5 h-3.5 w-3.5 shrink-0 text-accent-green" />
                  <p className="leading-relaxed text-ink-secondary">{msg}</p>
                </div>
              ))}
              <div ref={messagesEndRef} />
            </div>
          )}

          {/* Note about background running */}
          {running && (
            <p className="mt-3 text-center text-xs text-ink-muted">
              研究任务在后台运行中，你可以切换到其他页面，稍后回来查看结果
            </p>
          )}
          {cancelled && (
            <div className="mt-3 flex items-center justify-center gap-2 text-xs text-red-500">
              <Square className="h-3 w-3 fill-current" />
              本次研究已停止
            </div>
          )}
        </div>
      )}

      {/* Agent status panel */}
      {Object.keys(agentStatuses).length > 0 && (
        <AgentStatusPanel agents={agentStatuses} />
      )}

      {/* Result */}
      {result && (
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <CheckCircle2 className="h-5 w-5 text-accent-green" />
              <span className="text-sm font-semibold text-ink-primary">研究完成</span>
            </div>
            <button
              onClick={reset}
              className="inline-flex items-center gap-1.5 rounded-lg border border-fresh-border bg-fresh-surface px-3 py-1.5 text-sm text-ink-secondary hover:text-accent-green"
            >
              <RotateCcw className="h-3.5 w-3.5" />
              重新研究
            </button>
          </div>
          <ReportView result={result} />
        </div>
      )}

    </div>
  );
}
