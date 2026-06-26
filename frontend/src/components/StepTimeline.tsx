import { Check, Loader2 } from 'lucide-react';
import { cn } from '@/lib/utils';
import { useResearch, type StepId } from '@/hooks/useResearch';
import { useLang } from '@/i18n';

export default function StepTimeline({
  currentStep,
  completedSteps,
}: {
  currentStep: StepId | null;
  completedSteps: StepId[];
}) {
  const { steps } = useResearch();
  const { t } = useLang();

  const stepLabel = (id: StepId) => t(`step.${id}.label`);
  const stepDesc = (id: StepId) => t(`step.${id}.desc`);

  return (
    <div className="relative space-y-4">
      {steps.map((step, idx) => {
        const isActive = currentStep === step.id;
        const isDone = completedSteps.includes(step.id);
        const isPending = !isActive && !isDone;

        return (
          <div
            key={step.id}
            className={cn(
              'relative flex items-start gap-4 rounded-xl border p-4 transition-all',
              isActive && 'border-accent-green/40 bg-accent-green/5 shadow-[0_0_20px_rgba(16,185,129,0.08)]',
              isDone && 'border-fresh-border bg-fresh-subtle/40',
              isPending && 'border-fresh-border/60 bg-fresh-surface/40 opacity-70'
            )}
          >
            <div
              className={cn(
                'flex h-8 w-8 shrink-0 items-center justify-center rounded-full border text-sm font-bold',
                isDone
                  ? 'border-accent-green bg-accent-green text-white'
                  : isActive
                  ? 'border-accent-green text-accent-green'
                  : 'border-fresh-border text-ink-muted'
              )}
            >
              {isDone ? <Check className="w-4 h-4" /> : idx + 1}
            </div>
            <div className="flex-1">
              <div className="flex items-center gap-2">
                <h4
                  className={cn(
                    'font-display font-semibold',
                    isActive ? 'text-accent-green' : 'text-ink-primary'
                  )}
                >
                  {stepLabel(step.id)}
                </h4>
                {isActive && <Loader2 className="h-4 w-4 animate-spin text-accent-green" />}
              </div>
              <p className="mt-1 text-sm text-ink-secondary">{stepDesc(step.id)}</p>
            </div>
          </div>
        );
      })}
    </div>
  );
}
