import { useRef } from 'react';
import { gsap } from 'gsap';
import { useGSAP } from '@gsap/react';
import { agents } from '@/data/agents';
import { useLang } from '@/i18n';
import AgentCard from './AgentCard';

export default function TeamGrid() {
  const headerRef = useRef<HTMLDivElement>(null);
  const { t } = useLang();

  useGSAP(() => {
    gsap.from(headerRef.current?.children || [], {
      y: 20,
      autoAlpha: 0,
      duration: 0.5,
      stagger: 0.08,
      ease: 'power2.out',
    });
  }, { scope: headerRef });

  return (
    <section className="px-6 py-8">
      <div className="max-w-7xl mx-auto">
        {/* Compact header */}
        <div ref={headerRef} className="mb-6 flex items-center gap-3">
          <span className="inline-block rounded-full border border-accent-green/25 bg-accent-green/10 px-3 py-0.5 text-xs font-semibold text-accent-green">
            {t('team.badge')}
          </span>
          <h2 className="font-display text-xl font-bold text-ink-primary">
            {t('team.title1')} <span className="gradient-text">{t('team.title2')}</span>
          </h2>
          <span className="ml-auto text-sm text-ink-muted">{agents.length} agents</span>
        </div>

        {/* Compact grid — 4 columns on desktop */}
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
          {agents.map((agent, i) => (
            <AgentCard key={agent.id} agent={agent} index={i} />
          ))}
        </div>
      </div>
    </section>
  );
}
