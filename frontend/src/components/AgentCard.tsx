import { useRef } from 'react';
import { gsap } from 'gsap';
import { useGSAP } from '@gsap/react';
import { cn } from '@/lib/utils';
import { Agent } from '@/data/agents';
import { useLang } from '@/i18n';

const accentMap = {
  green: { text: 'text-accent-green', bg: 'bg-accent-green/10', ring: 'group-hover:ring-accent-green/30' },
  mint: { text: 'text-accent-mint', bg: 'bg-accent-mint/10', ring: 'group-hover:ring-accent-mint/30' },
  lime: { text: 'text-accent-lime', bg: 'bg-accent-lime/10', ring: 'group-hover:ring-accent-lime/30' },
  leaf: { text: 'text-accent-leaf', bg: 'bg-accent-leaf/10', ring: 'group-hover:ring-accent-leaf/30' },
  teal: { text: 'text-teal-600', bg: 'bg-teal-500/10', ring: 'group-hover:ring-teal-500/30' },
};

export default function AgentCard({ agent, index }: { agent: Agent; index: number }) {
  const cardRef = useRef<HTMLDivElement>(null);
  const { t } = useLang();
  const a = accentMap[agent.accent];

  useGSAP(() => {
    gsap.from(cardRef.current, {
      y: 20,
      autoAlpha: 0,
      duration: 0.5,
      delay: (index % 4) * 0.06,
      ease: 'power2.out',
    });
  }, { scope: cardRef });

  return (
    <div
      ref={cardRef}
      className="group relative flex items-start gap-3 rounded-xl border border-fresh-border bg-fresh-surface p-4 shadow-sm ring-1 ring-transparent transition-all duration-200 hover:-translate-y-0.5 hover:shadow-md"
    >
      {/* Avatar */}
      <div className={cn(
        'flex h-10 w-10 shrink-0 items-center justify-center rounded-lg text-sm font-bold font-display',
        a.bg, a.text
      )}>
        {agent.icon}
      </div>
      {/* Content */}
      <div className="min-w-0 flex-1">
        <div className="flex items-center gap-2">
          <h3 className="truncate text-sm font-semibold text-ink-primary">{agent.name}</h3>
          <span className={cn('shrink-0 rounded-full px-2 py-0.5 text-[10px] font-medium uppercase tracking-wide', a.bg, a.text)}>
            {t(`role.${agent.role}`)}
          </span>
        </div>
        <p className="mt-1 text-xs leading-relaxed text-ink-secondary line-clamp-2">
          {t(agent.tagline)}
        </p>
      </div>
    </div>
  );
}
