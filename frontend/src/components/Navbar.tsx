import { useState, useRef } from 'react';
import { Link } from 'react-router-dom';
import { Menu, X, LayoutDashboard, Leaf } from 'lucide-react';
import { cn } from '@/lib/utils';
import { useGSAP } from '@gsap/react';
import { gsap } from 'gsap';
import { useLang } from '@/i18n';
import LanguageToggle from './LanguageToggle';

export default function Navbar() {
  const [open, setOpen] = useState(false);
  const navRef = useRef<HTMLElement>(null);
  const { t } = useLang();

  useGSAP(() => {
    gsap.from(navRef.current, { y: -20, autoAlpha: 0, duration: 0.6, ease: 'power2.out' });
  }, { scope: navRef });

  return (
    <nav
      ref={navRef}
      className="sticky top-0 z-50 backdrop-blur-md bg-fresh-bg/75 border-b border-fresh-border"
    >
      <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
        <Link to="/" className="flex items-center gap-2 group">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-accent-green to-accent-mint flex items-center justify-center shadow-md shadow-accent-green/20">
            <Leaf className="w-5 h-5 text-white" />
          </div>
          <span className="font-display font-bold text-lg tracking-tight text-ink-primary group-hover:text-accent-green transition-colors">
            Deep Research
          </span>
        </Link>

        <div className="hidden md:flex items-center gap-3">
          <LanguageToggle />
          <Link
            to="/dashboard"
            className="inline-flex items-center gap-2 rounded-full bg-accent-green px-5 py-2 text-sm font-semibold text-white shadow-md shadow-accent-green/20 transition-transform hover:scale-105"
          >
            <LayoutDashboard className="w-4 h-4" />
            {t('nav.dashboard')}
          </Link>
        </div>

        <div className="flex md:hidden items-center gap-2">
          <LanguageToggle />
          <button
            className="p-2 rounded-xl bg-fresh-subtle text-ink-primary"
            onClick={() => setOpen(!open)}
            aria-label={t('nav.toggleMenu')}
          >
            {open ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
          </button>
        </div>
      </div>

      {open && (
        <div className="md:hidden border-t border-fresh-border bg-fresh-bg px-6 py-4 space-y-2">
          <Link
            to="/dashboard"
            onClick={() => setOpen(false)}
            className="flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-semibold bg-accent-green/10 text-accent-green"
          >
            <LayoutDashboard className="w-4 h-4" />
            {t('nav.dashboard')}
          </Link>
        </div>
      )}
    </nav>
  );
}
