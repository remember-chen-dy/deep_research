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
} from 'lucide-react';
import { useLang } from '@/i18n';

export default function DashboardOverview() {
  const { t } = useLang();

  const stats = [
    { label: t('overview.statRuns'), value: '128', icon: Search, color: 'from-accent-green/15 to-accent-mint/5 text-accent-green' },
    { label: t('overview.statAgents'), value: '5', icon: Users, color: 'from-accent-mint/15 to-accent-green/5 text-accent-mint' },
    { label: t('overview.statReports'), value: '96', icon: FileText, color: 'from-accent-lime/15 to-accent-lime/5 text-accent-lime' },
    { label: t('overview.statCompletion'), value: '87%', icon: TrendingUp, color: 'from-accent-leaf/15 to-accent-leaf/5 text-accent-leaf' },
  ];

  const recentActivity = [
    { title: t('activity.0'), status: 'completed', time: '2h' },
    { title: t('activity.1'), status: 'completed', time: '5h' },
    { title: t('activity.2'), status: 'in-progress', time: '1d' },
    { title: t('activity.3'), status: 'completed', time: '2d' },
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
      <div className="relative overflow-hidden rounded-2xl border border-fresh-border bg-gradient-to-br from-fresh-surface to-fresh-subtle/40 p-8 shadow-sm">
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
        {/* Recent activity */}
        <div className="lg:col-span-2 rounded-2xl border border-fresh-border bg-fresh-surface p-6 shadow-sm">
          <div className="mb-5 flex items-center justify-between">
            <h3 className="font-display text-lg font-semibold text-ink-primary">{t('overview.recentActivity')}</h3>
            <Activity className="w-5 h-5 text-ink-muted" />
          </div>
          <div className="space-y-1">
            {recentActivity.map((item, i) => (
              <div
                key={i}
                className="flex items-center gap-3 rounded-xl px-3 py-3 transition-colors hover:bg-fresh-subtle/50"
              >
                {item.status === 'completed' ? (
                  <CheckCircle2 className="w-5 h-5 shrink-0 text-accent-green" />
                ) : (
                  <Clock className="w-5 h-5 shrink-0 text-accent-lime" />
                )}
                <div className="flex-1 min-w-0">
                  <p className="truncate text-sm font-medium text-ink-primary">{item.title}</p>
                  <p className="text-xs text-ink-muted">{item.time}</p>
                </div>
                <span
                  className={
                    item.status === 'completed'
                      ? 'rounded-full bg-accent-green/10 px-2.5 py-0.5 text-xs font-medium text-accent-green'
                      : 'rounded-full bg-accent-lime/10 px-2.5 py-0.5 text-xs font-medium text-accent-lime'
                  }
                >
                  {item.status === 'completed' ? t('overview.done') : t('overview.running')}
                </span>
              </div>
            ))}
          </div>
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
