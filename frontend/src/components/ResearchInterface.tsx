import { useState, useRef } from 'react';
import { gsap } from 'gsap';
import { useGSAP } from '@gsap/react';
import { Search, RotateCcw, Sparkles, AlertCircle } from 'lucide-react';
import { useResearch } from '@/hooks/useResearch';
import { useLang } from '@/i18n';
import StepTimeline from './StepTimeline';
import ReportView from './ReportView';

export default function ResearchInterface() {
  const [input, setInput] = useState('');
  const {
    running,
    currentStep,
    completedSteps,
    progressMessages,
    result,
    error,
    runResearch,
    reset,
  } = useResearch();
  const container = useRef<HTMLDivElement>(null);
  const { t } = useLang();

  useGSAP(() => {
    gsap.from(container.current?.querySelectorAll('.animate-in') || [], {
      y: 24,
      autoAlpha: 0,
      duration: 0.6,
      stagger: 0.1,
      ease: 'power2.out',
    });
  }, { scope: container });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || running) return;
    runResearch(input.trim());
  };

  return (
    <div ref={container} className="max-w-4xl mx-auto px-6 py-12">
      <div className="animate-in mb-8 text-center">
        <span className="inline-flex items-center gap-2 rounded-full border border-accent-green/25 bg-accent-green/10 px-4 py-1 text-xs font-semibold uppercase tracking-widest text-accent-green">
          <Sparkles className="w-3.5 h-3.5" />
          {t('research.badge')}
        </span>
        <h2 className="mt-4 font-display text-3xl font-bold md:text-4xl">{t('research.title')}</h2>
        <p className="mt-2 text-ink-secondary">{t('research.subtitle')}</p>
      </div>

      <form onSubmit={handleSubmit} className="animate-in mb-10">
        <div className="flex flex-col gap-3 rounded-2xl border border-fresh-border bg-fresh-surface p-2 shadow-sm sm:flex-row">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder={t('research.placeholder')}
            className="flex-1 rounded-xl bg-transparent px-4 py-3 text-ink-primary placeholder:text-ink-muted focus:outline-none focus:ring-2 focus:ring-accent-green/25"
          />
          <button
            type="submit"
            disabled={running || !input.trim()}
            className="inline-flex items-center justify-center gap-2 rounded-xl bg-accent-green px-6 py-3 font-semibold text-white transition-all hover:bg-accent-leaf disabled:cursor-not-allowed disabled:opacity-50"
          >
            {running ? t('research.running') : t('research.run')}
            <Search className="w-4 h-4" />
          </button>
        </div>
      </form>

      {/* Error */}
      {error && (
        <div className="animate-in mb-6 flex items-start gap-3 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
          <div>
            <p className="font-semibold">Research failed</p>
            <p className="mt-1 text-red-600">{error}</p>
          </div>
        </div>
      )}

      {/* Progress */}
      {(running || completedSteps.length > 0) && (
        <div className="animate-in mb-10">
          <div className="mb-4 flex items-center justify-between">
            <h3 className="font-display text-xl font-semibold">{t('research.progress')}</h3>
            {!running && (
              <button
                onClick={reset}
                className="inline-flex items-center gap-1.5 text-sm text-ink-secondary hover:text-accent-green"
              >
                <RotateCcw className="w-4 h-4" />
                {t('research.reset')}
              </button>
            )}
          </div>
          <StepTimeline currentStep={currentStep} completedSteps={completedSteps} />

          {/* Live progress messages */}
          {running && progressMessages.length > 0 && (
            <div className="mt-4 max-h-40 overflow-y-auto rounded-xl border border-fresh-border bg-fresh-subtle p-4">
              <p className="mb-2 text-xs font-semibold uppercase tracking-wider text-ink-muted">Live</p>
              {progressMessages.slice(-8).map((msg, i) => (
                <p key={i} className="text-xs text-ink-secondary leading-relaxed">{msg}</p>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Result */}
      {result && (
        <div className="animate-in">
          <ReportView result={result} />
        </div>
      )}
    </div>
  );
}
