import { useState } from 'react';
import { Link, Outlet, useLocation } from 'react-router-dom';
import {
  LayoutDashboard,
  Search,
  Users,
  BookOpen,
  Leaf,
  Menu,
  X,
  ArrowLeft,
  Bell,
} from 'lucide-react';
import { cn } from '@/lib/utils';
import { useLang } from '@/i18n';
import LanguageToggle from './LanguageToggle';

function isActive(pathname: string, to: string, end: boolean) {
  return end ? pathname === to : pathname.startsWith(to);
}

export default function DashboardLayout() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const location = useLocation();
  const { t } = useLang();

  const navItems = [
    { to: '/dashboard', label: t('dash.overview'), icon: LayoutDashboard, end: true },
    { to: '/dashboard/research', label: t('dash.research'), icon: Search, end: false },
    { to: '/dashboard/team', label: t('dash.team'), icon: Users, end: false },
    { to: '/dashboard/resources', label: t('dash.resources'), icon: BookOpen, end: false },
  ];

  const currentLabel =
    navItems.find((item) => isActive(location.pathname, item.to, item.end))?.label ?? t('dash.overview');

  return (
    <div className="min-h-screen bg-fresh-bg flex">
      {/* Mobile overlay */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 z-40 bg-ink-primary/20 backdrop-blur-sm lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={cn(
          'fixed inset-y-0 left-0 z-50 w-64 transform border-r border-fresh-border bg-fresh-surface transition-transform duration-300 lg:translate-x-0 lg:static lg:z-auto',
          sidebarOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'
        )}
      >
        {/* Sidebar header */}
        <div className="flex h-16 items-center justify-between border-b border-fresh-border px-5">
          <Link to="/" className="flex items-center gap-2">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-accent-green to-accent-mint flex items-center justify-center shadow-md shadow-accent-green/20">
              <Leaf className="w-5 h-5 text-white" />
            </div>
            <span className="font-display font-bold text-base tracking-tight text-ink-primary">
              Deep Research
            </span>
          </Link>
          <button
            className="lg:hidden p-1.5 rounded-lg text-ink-secondary hover:bg-fresh-subtle"
            onClick={() => setSidebarOpen(false)}
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Sidebar nav */}
        <nav className="flex flex-col gap-1 p-4">
          <p className="px-3 pb-2 text-xs font-semibold uppercase tracking-wider text-ink-muted">
            {t('dash.menu')}
          </p>
          {navItems.map(({ to, label, icon: Icon, end }) => {
            const active = isActive(location.pathname, to, end);
            return (
              <Link
                key={to}
                to={to}
                onClick={() => setSidebarOpen(false)}
                className={cn(
                  'flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-all',
                  active
                    ? 'bg-accent-green/10 text-accent-green shadow-[0_0_16px_rgba(16,185,129,0.08)]'
                    : 'text-ink-secondary hover:bg-fresh-subtle/60 hover:text-ink-primary'
                )}
              >
                <Icon className={cn('w-[18px] h-[18px]', active && 'text-accent-green')} />
                {label}
              </Link>
            );
          })}
        </nav>

        {/* Sidebar footer — back to home */}
        <div className="absolute bottom-0 left-0 right-0 border-t border-fresh-border p-4">
          <Link
            to="/"
            className="flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium text-ink-secondary transition-colors hover:bg-fresh-subtle/60 hover:text-ink-primary"
          >
            <ArrowLeft className="w-[18px] h-[18px]" />
            {t('dash.backHome')}
          </Link>
        </div>
      </aside>

      {/* Main content area */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Top bar */}
        <header className="sticky top-0 z-30 flex h-16 items-center justify-between border-b border-fresh-border bg-fresh-bg/80 px-6 backdrop-blur-md">
          <div className="flex items-center gap-3">
            <button
              className="lg:hidden p-2 rounded-lg text-ink-secondary hover:bg-fresh-subtle"
              onClick={() => setSidebarOpen(true)}
            >
              <Menu className="w-5 h-5" />
            </button>
            <h1 className="font-display text-lg font-bold text-ink-primary">{currentLabel}</h1>
          </div>
          <div className="flex items-center gap-3">
            <LanguageToggle />
            <button className="relative p-2 rounded-lg text-ink-secondary hover:bg-fresh-subtle hover:text-ink-primary transition-colors">
              <Bell className="w-5 h-5" />
              <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-accent-lime" />
            </button>
            <div className="w-9 h-9 rounded-full bg-gradient-to-br from-accent-green to-accent-mint flex items-center justify-center text-sm font-bold text-white">
              R
            </div>
          </div>
        </header>

        {/* Page content */}
        <main className="flex-1 p-6 lg:p-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
