import { useRef } from 'react';
import { gsap } from 'gsap';
import { useGSAP } from '@gsap/react';
import { ListTodo, Search, Brain, FileText } from 'lucide-react';
import { useLang } from '@/i18n';

export default function FeatureGrid() {
  const ref = useRef<HTMLDivElement>(null);
  const { t } = useLang();

  const features = [
    { icon: ListTodo, title: t('feature.plan'), desc: t('feature.planDesc') },
    { icon: Search, title: t('feature.research'), desc: t('feature.researchDesc') },
    { icon: Brain, title: t('feature.think'), desc: t('feature.thinkDesc') },
    { icon: FileText, title: t('feature.report'), desc: t('feature.reportDesc') },
  ];

  useGSAP(() => {
    gsap.from(ref.current?.querySelectorAll('.feature-card') || [], {
      y: 30,
      autoAlpha: 0,
      duration: 0.6,
      stagger: 0.1,
      ease: 'power2.out',
      scrollTrigger: {
        trigger: ref.current,
        start: 'top 80%',
      },
    });
  }, { scope: ref });

  return (
    <section ref={ref} className="py-24 px-6">
      <div className="max-w-7xl mx-auto">
        <div className="mb-12 text-center">
          <h2 className="font-display text-3xl font-bold md:text-4xl">{t('feature.title')}</h2>
          <p className="mt-3 text-ink-secondary">{t('feature.subtitle')}</p>
        </div>
        <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-4">
          {features.map(({ icon: Icon, title, desc }) => (
            <div
              key={title}
              className="feature-card rounded-2xl border border-fresh-border bg-fresh-surface p-6 shadow-sm transition-all hover:border-accent-green/30 hover:shadow-lg hover:shadow-accent-green/5"
            >
              <div className="mb-4 inline-flex rounded-xl bg-fresh-subtle p-3 text-accent-green">
                <Icon className="w-6 h-6" />
              </div>
              <h3 className="font-display text-xl font-semibold">{title}</h3>
              <p className="mt-2 text-sm leading-relaxed text-ink-secondary">{desc}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
