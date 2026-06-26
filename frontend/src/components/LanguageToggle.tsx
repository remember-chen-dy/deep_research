import { Languages } from 'lucide-react';
import { useLang } from '@/i18n';
import { cn } from '@/lib/utils';

export default function LanguageToggle({ className }: { className?: string }) {
  const { lang, toggle } = useLang();

  return (
    <button
      onClick={toggle}
      className={cn(
        'inline-flex items-center gap-1.5 rounded-full border border-fresh-border bg-fresh-surface px-3 py-1.5 text-xs font-semibold text-ink-secondary transition-colors hover:border-accent-green/40 hover:text-accent-green',
        className
      )}
      aria-label="Toggle language"
    >
      <Languages className="w-3.5 h-3.5" />
      {lang === 'en' ? '中文' : 'EN'}
    </button>
  );
}
