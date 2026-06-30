import { useEffect, useState } from 'react';
import { listAgents, type AgentConfig } from '@/api';
import { cn } from '@/lib/utils';
import { Wrench } from 'lucide-react';

// Agent 头像颜色（循环使用）
const AVATAR_COLORS = [
  { text: 'text-white', bg: 'bg-accent-green' },
  { text: 'text-white', bg: 'bg-blue-500' },
  { text: 'text-white', bg: 'bg-violet-500' },
  { text: 'text-white', bg: 'bg-amber-500' },
  { text: 'text-white', bg: 'bg-rose-500' },
  { text: 'text-white', bg: 'bg-teal-500' },
  { text: 'text-white', bg: 'bg-indigo-500' },
];

function getAvatarColor(index: number) {
  return AVATAR_COLORS[index % AVATAR_COLORS.length];
}

function getInitial(name: string): string {
  // 取第一个字作为头像
  return name.charAt(0);
}

export default function TeamPage() {
  const [agents, setAgents] = useState<AgentConfig[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    listAgents(true)
      .then(setAgents)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20">
        <div className="h-8 w-8 animate-spin rounded-full border-2 border-accent-green border-t-transparent" />
      </div>
    );
  }

  if (error) {
    return (
      <div className="px-6 py-8">
        <div className="mx-auto max-w-7xl rounded-xl border border-red-200 bg-red-50 p-6 text-red-700">
          加载失败: {error}
        </div>
      </div>
    );
  }

  return (
    <section className="px-6 py-8">
      <div className="mx-auto max-w-7xl">
        {/* 标题 */}
        <div className="mb-6 flex items-center gap-3">
          <span className="inline-block rounded-full border border-accent-green/25 bg-accent-green px-3 py-0.5 text-xs font-semibold text-white">
            团队
          </span>
          <h2 className="font-display text-xl font-bold text-ink-primary">
            研究 <span className="gradient-text">团队</span>
          </h2>
          <span className="ml-auto text-sm text-ink-muted">{agents.length} 个 Agent</span>
        </div>

        {/* Agent 网格 */}
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
          {agents.map((agent, i) => {
            const avatar = getAvatarColor(i);
            return (
              <div
                key={agent.id}
                className="group relative flex items-start gap-3 rounded-xl border border-fresh-border bg-fresh-surface p-4 shadow-sm transition-all duration-200 hover:-translate-y-0.5 hover:shadow-md"
              >
                {/* 头像 */}
                <div
                  className={cn(
                    'flex h-10 w-10 shrink-0 items-center justify-center rounded-lg text-sm font-bold',
                    avatar.bg,
                    avatar.text,
                  )}
                >
                  {getInitial(agent.name)}
                </div>

                {/* 内容 */}
                <div className="min-w-0 flex-1">
                  <div className="flex items-center gap-2">
                    <h3 className="truncate text-sm font-semibold text-ink-primary">
                      {agent.name}
                    </h3>
                    <span className="shrink-0 rounded-full bg-fresh-subtle px-2 py-0.5 text-[10px] font-medium text-ink-muted">
                      {agent.id}
                    </span>
                  </div>
                  <p className="mt-1 text-xs leading-relaxed text-ink-secondary line-clamp-2">
                    {agent.description}
                  </p>

                  {/* 工具列表 */}
                  {agent.tools.length > 0 && (
                    <div className="mt-2 flex flex-wrap gap-1">
                      {agent.tools.map((tool) => (
                        <span
                          key={tool}
                          className="inline-flex items-center gap-0.5 rounded bg-fresh-subtle px-1.5 py-0.5 text-[10px] text-ink-muted"
                        >
                          <Wrench className="h-2.5 w-2.5" />
                          {tool}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}
