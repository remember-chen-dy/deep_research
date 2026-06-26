import { useRef } from 'react';
import { Link } from 'react-router-dom';
import { gsap } from 'gsap';
import { useGSAP } from '@gsap/react';
import { ArrowRight, LayoutDashboard } from 'lucide-react';
import { useLang } from '@/i18n';

export default function Hero() {
  const container = useRef<HTMLDivElement>(null);
  const { t } = useLang();

  useGSAP(() => {
    const tl = gsap.timeline({ defaults: { ease: 'power2.out' } });
    tl.from('.hero-badge', { y: 20, autoAlpha: 0, duration: 0.5 })
      .from('.hero-title', { y: 30, autoAlpha: 0, duration: 0.8 }, '-=0.2')
      .from('.hero-subtitle', { y: 20, autoAlpha: 0, duration: 0.6 }, '-=0.5')
      .from('.hero-cta', { y: 20, autoAlpha: 0, duration: 0.6, stagger: 0.1 }, '-=0.3');
  }, { scope: container });

  return (
    <section ref={container} className="relative overflow-hidden px-6 pt-24 pb-32">
      {/* Decorative blobs */}
      <div className="pointer-events-none absolute inset-0 opacity-60">
        <div className="absolute -top-1/4 left-1/2 h-[600px] w-[600px] -translate-x-1/2 rounded-full bg-accent-mint/15 blur-3xl animate-float" />
        <div className="absolute top-1/3 right-0 h-[500px] w-[500px] rounded-full bg-accent-lime/10 blur-3xl" />
        <div className="absolute bottom-0 left-1/4 h-[300px] w-[300px] rounded-full bg-accent-leaf/10 blur-3xl" />
      </div>

      {/* Floating leaf icons */}
      <div className="pointer-events-none absolute inset-0 overflow-hidden">
        <svg className="absolute top-20 left-[10%] w-8 h-8 text-accent-green/20 animate-float" viewBox="0 0 24 24" fill="currentColor"><path d="M17 8C8 10 5.9 16.17 3.82 21.34l1.89.66.95-2.3c.48.17.98.3 1.34.3 7 0 12-3.5 12-10V8zm-4 6c-1 1-3 1-4 0-1-1-1-3 0-4s3-1 4 0 1 3 0 4z"/></svg>
        <svg className="absolute top-40 right-[12%] w-6 h-6 text-accent-mint/25 animate-float" style={{ animationDelay: '1s' }} viewBox="0 0 24 24" fill="currentColor"><path d="M17 8C8 10 5.9 16.17 3.82 21.34l1.89.66.95-2.3c.48.17.98.3 1.34.3 7 0 12-3.5 12-10V8z"/></svg>
      </div>

      <div className="relative max-w-5xl mx-auto text-center">
        <span className="hero-badge inline-flex items-center gap-2 rounded-full border border-fresh-border bg-fresh-surface px-4 py-1.5 text-xs font-semibold uppercase tracking-widest text-accent-green shadow-sm">
          <LayoutDashboard className="w-3.5 h-3.5" />
          {t('hero.badge')}
        </span>
        <h1 className="hero-title mt-6 font-display text-5xl font-extrabold leading-[1.1] md:text-7xl">
          {t('hero.title1')} <br />
          <span className="gradient-text">{t('hero.title2')}</span>
        </h1>
        <p className="hero-subtitle mx-auto mt-6 max-w-2xl text-lg text-ink-secondary md:text-xl">
          {t('hero.subtitle')}
        </p>
        <div className="hero-cta mt-10 flex flex-wrap items-center justify-center gap-4">
          <Link
            to="/dashboard"
            className="inline-flex items-center gap-2 rounded-xl bg-accent-green px-6 py-3 font-semibold text-white shadow-lg shadow-accent-green/25 transition-transform hover:scale-105"
          >
            {t('hero.ctaPrimary')}
            <ArrowRight className="w-4 h-4" />
          </Link>
          <Link
            to="/dashboard/team"
            className="inline-flex items-center gap-2 rounded-xl border border-fresh-border bg-fresh-surface px-6 py-3 font-semibold text-ink-primary transition-colors hover:border-accent-green/40 hover:text-accent-green"
          >
            {t('hero.ctaSecondary')}
          </Link>
        </div>
      </div>
    </section>
  );
}
