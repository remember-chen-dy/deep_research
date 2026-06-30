import { Loader2, CheckCircle2, Circle, Users } from 'lucide-react';
import { cn } from '@/lib/utils';
import type { AgentStatus } from '@/store/research';

const STATUS_CONFIG = {
  idle: {
    icon: Circle,
    color: 'text-ink-muted',
    bg: 'bg-fresh-subtle',
    border: 'border-fresh-border',
    label: '待命',
  },
  working: {
    icon: Loader2,
    color: 'text-accent-green',
    bg: 'bg-accent-green/10',
    border: 'border-accent-green/30',
    label: '工作中',
  },
  done: {
    icon: CheckCircle2,
    color: 'text-emerald-500',
    bg: 'bg-emerald-500/10',
    border: 'border-emerald-500/30',
    label: '完成',
  },
} as const;

// Agent icon initials (first char of name)
function getInitial(name: string): string {
  return name.charAt(0);
}

// Color palette for agent avatars
const AVATAR_COLORS = [
  { text: 'text-accent-green', bg: 'bg-accent-green/10' },
  { text: 'text-blue-500', bg: 'bg-blue-500/10' },
  { text: 'text-violet-500', bg: 'bg-violet-500/10' },
  { text: 'text-amber-500', bg: 'bg-amber-500/10' },
  { text: 'text-rose-500', bg: 'bg-rose-500/10' },
  { text: 'text-teal-500', bg: 'bg-teal-500/10' },
  { text: 'text-indigo-500', bg: 'bg-indigo-500/10' },
];

function getAvatarColor(index: number) {
  return AVATAR_COLORS[index % AVATAR_COLORS.length];
}

interface AgentStatusPanelProps {
  agents: Record<string, AgentStatus>;
}

export default function AgentStatusPanel({ agents }: AgentStatusPanelProps) {
  const agentList = Object.values(agents);
  if (agentList.length === 0) return null;

  const workingCount = agentList.filter((a) => a.status === 'working').length;
  const doneCount = agentList.filter((a) => a.status === 'done').length;

  return (
    <div className="rounded-2xl border border-fresh-border bg-fresh-surface p-6 shadow-sm">
      {/* Header */}
      <div className="mb-4 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Users className="h-4 w-4 text-accent-green" />
          <span className="text-sm font-semibold text-ink-primary">研究团队</span>
          <span className="text-xs text-ink-muted">({agentList.length} 个 Agent)</span>
        </div>
        <div className="flex items-center gap-3 text-xs text-ink-muted">
          {workingCount > 0 && (
            <span className="flex items-center gap-1 text-accent-green">
              <Loader2 className="h-3 w-3 animate-spin" />
              {workingCount} 工作中
            </span>
          )}
          {doneCount > 0 && (
            <span className="flex items-center gap-1 text-emerald-500">
              <CheckCircle2 className="h-3 w-3" />
              {doneCount} 完成
            </span>
          )}
        </div>
      </div>

      {/* Agent cards */}
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
        {agentList.map((agent, i) => {
          const cfg = STATUS_CONFIG[agent.status];
          const StatusIcon = cfg.icon;
          const avatar = getAvatarColor(i);

          return (
            <div
              key={agent.id}
              className={cn(
                'flex items-start gap-3 rounded-xl border p-3 transition-all duration-300',
                agent.status === 'working'
                  ? `${cfg.border} ${cfg.bg} shadow-sm`
                  : 'border-fresh-border bg-fresh-subtle',
              )}
            >
              {/* Avatar */}
              <div
                className={cn(
                  'flex h-9 w-9 shrink-0 items-center justify-center rounded-lg text-sm font-bold',
                  avatar.bg,
                  avatar.text,
                )}
              >
                {getInitial(agent.name)}
              </div>

              {/* Content */}
              <div className="min-w-0 flex-1">
                <div className="flex items-center gap-2">
                  <span className="truncate text-sm font-medium text-ink-primary">
                    {agent.name}
                  </span>
                  <StatusIcon
                    className={cn(
                      'h-3.5 w-3.5 shrink-0',
                      cfg.color,
                      agent.status === 'working' && 'animate-spin',
                    )}
                  />
                </div>
                <p className="mt-0.5 text-xs text-ink-muted line-clamp-1">
                  {agent.description}
                </p>
                {agent.lastMessage && (
                  <p className={cn('mt-1 text-xs leading-relaxed line-clamp-2', cfg.color)}>
                    {agent.lastMessage}
                  </p>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
