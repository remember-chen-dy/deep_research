import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Search,
  Users,
  FileText,
  TrendingUp,
  ArrowRight,
  CheckCircle2,
  Clock,
  Activity,
  AlertCircle,
} from 'lucide-react';
import { useLang } from '@/i18n';
import { listResearch, type ResearchListItem } from '@/api';

function timeAgo(dateStr: string): string {
  const diff = Date.now() - new Date(dateStr).getTime();
  const mins = Math.floor(diff / 60000);
  if (mins < 1) return 'now';
  if (mins < 60) return `${mins}m`;
  const hours = Math.floor(mins / 60);
  if (hours < 24) return `${hours}h`;
  const days = Math.floor(hours / 24);
  return `${days}d`;
}

export default function DashboardOverview() {
  const { t } = useLang();
  const [recent, setRecent] = useState<ResearchListItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    listResearch(10, 0)
      .then(setRecent)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const completedCount = recent.filter((r) => r.status === 'completed').length;
  const totalCount = recent.length;

  const stats = [
    { label: t('overview.statRuns'), value: String(totalCount), icon: Search, color: 'from-accent-green/15 to-accent-mint/5 text-accent-green' },
    { label: t('overview.statAgents'), value: '5', icon: Users, color: 'from-accent-mint/15 to-accent-green/5 text-accent-mint' },
    { label: t('overview.statReports'), value: String(completedCount), icon: FileText, color: 'from-accent-lime/15 to-accent-lime/5 text-accent-lime' },
    { label: t('overview.statCompletion'), value: totalCount ? `${Math.round((completedCount / totalCount) * 100)}%` : '—', icon: TrendingUp, color: 'from-accent-leaf/15 to-accent-leaf/5 text-accent-leaf' },
  ];

  const agentSummary = [
    { name: 'Orchestrator', role: t('dash.overview'), status: 'idle' },
    { name: 'Researcher', role: t('dash.research'), status: 'active' },
    { name: 'Think Tool', role: t('step.think.label'), status: 'idle' },
    { name: 'Synthesizer', role: t('step.synthesize.label'), status: 'idle' },
  ];

  return (
    <div className="mx-auto max-w-7xl space-y-8">
      {/* Welcome banner */}
      <div className="relative overflow-hidden rounded-2xl border border-fresh-border bg-fresh-surface p-8 shadow-sm">
        <div className="pointer-events-none absolute -top-12 -right-12 h-48 w-48 rounded-full bg-accent-mint/15 blur-3xl" />
        <div className="relative">
          <h2 className="font-display text-2xl font-bold text-ink-primary md:text-3xl">
            {t('overview.welcome')}
          </h2>
          <p className="mt-2 max-w-xl text-ink-secondary">{t('overview.welcomeDesc')}</p>
          <Link
            to="/dashboard/research"
            className="mt-5 inline-flex items-center gap-2 rounded-xl bg-accent-green px-5 py-2.5 text-sm font-semibold text-white shadow-lg shadow-accent-green/20 transition-transform hover:scale-105"
          >
            {t('overview.startResearch')}
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>
      </div>

      {/* Stat cards */}
      <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
        {stats.map(({ label, value, icon: Icon, color }) => (
          <div
            key={label}
            className="rounded-2xl border border-fresh-border bg-fresh-surface p-5 shadow-sm transition-all hover:shadow-md"
          >
            <div className={`mb-4 inline-flex rounded-xl bg-gradient-to-br ${color} p-2.5`}>
              <Icon className="w-5 h-5" />
            </div>
            <p className="font-display text-2xl font-bold text-ink-primary">{value}</p>
            <p className="mt-0.5 text-sm text-ink-secondary">{label}</p>
          </div>
        ))}
      </div>

      {/* Two-column section */}
      <div className="grid gap-6 lg:grid-cols-3">
        {/* Recent activity — real data */}
        <div className="lg:col-span-2 rounded-2xl border border-fresh-border bg-fresh-surface p-6 shadow-sm">
          <div className="mb-5 flex items-center justify-between">
            <h3 className="font-display text-lg font-semibold text-ink-primary">{t('overview.recentActivity')}</h3>
            <Activity className="w-5 h-5 text-ink-muted" />
          </div>

          {loading ? (
            <div className="flex items-center justify-center py-10 text-ink-muted">
              <Clock className="mr-2 h-4 w-4 animate-spin" />
              Loading...
            </div>
          ) : recent.length === 0 ? (
            <p className="py-8 text-center text-sm text-ink-muted">No research history yet.</p>
          ) : (
            <div className="space-y-1">
              {recent.map((item) => (
                <Link
                  key={item.id}
                  to="/dashboard/research"
                  className="flex items-center gap-3 rounded-xl px-3 py-3 transition-colors hover:bg-fresh-subtle"
                >
                  {item.status === 'completed' ? (
                    <CheckCircle2 className="w-5 h-5 shrink-0 text-accent-green" />
                  ) : item.status === 'failed' ? (
                    <AlertCircle className="w-5 h-5 shrink-0 text-red-400" />
                  ) : (
                    <Clock className="w-5 h-5 shrink-0 text-accent-lime" />
                  )}
                  <div className="flex-1 min-w-0">
                    <p className="truncate text-sm font-medium text-ink-primary">{item.query}</p>
                    <p className="text-xs text-ink-muted">{timeAgo(item.created_at)}</p>
                  </div>
                  <span
                    className={
                      item.status === 'completed'
                        ? 'rounded-full bg-accent-green/10 px-2.5 py-0.5 text-xs font-medium text-accent-green'
                        : item.status === 'failed'
                        ? 'rounded-full bg-red-50 px-2.5 py-0.5 text-xs font-medium text-red-500'
                        : 'rounded-full bg-accent-lime/10 px-2.5 py-0.5 text-xs font-medium text-accent-lime'
                    }
                  >
                    {item.status === 'completed'
                      ? t('overview.done')
                      : item.status === 'failed'
                      ? 'Failed'
                      : t('overview.running')}
                  </span>
                </Link>
              ))}
            </div>
          )}
        </div>

        {/* Agent status */}
        <div className="rounded-2xl border border-fresh-border bg-fresh-surface p-6 shadow-sm">
          <div className="mb-5 flex items-center justify-between">
            <h3 className="font-display text-lg font-semibold text-ink-primary">{t('overview.agentStatus')}</h3>
            <Users className="w-5 h-5 text-ink-muted" />
          </div>
          <div className="space-y-3">
            {agentSummary.map((agent) => (
              <div key={agent.name} className="flex items-center gap-3">
                <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-fresh-subtle text-sm font-bold text-accent-green">
                  {agent.name.charAt(0)}
                </div>
                <div className="flex-1 min-w-0">
                  <p className="truncate text-sm font-medium text-ink-primary">{agent.name}</p>
                  <p className="text-xs text-ink-muted">{agent.role}</p>
                </div>
                <span className="flex items-center gap-1.5">
                  <span
                    className={
                      agent.status === 'active'
                        ? 'h-2 w-2 rounded-full bg-accent-green animate-pulse-slow'
                        : 'h-2 w-2 rounded-full bg-ink-muted/40'
                    }
                  />
                  <span className="text-xs text-ink-muted">
                    {agent.status === 'active' ? t('overview.active') : t('overview.idle')}
                  </span>
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
