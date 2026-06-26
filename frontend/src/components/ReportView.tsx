import { FileText, ExternalLink } from 'lucide-react';
import { ResearchResult } from '@/hooks/useResearch';
import { useLang } from '@/i18n';

export default function ReportView({ result }: { result: ResearchResult }) {
  const { t } = useLang();
  return (
    <div className="rounded-2xl border border-fresh-border bg-fresh-surface p-6 shadow-sm md:p-8">
      <div className="mb-6 flex items-center gap-3">
        <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-accent-lime/15 text-accent-lime">
          <FileText className="w-5 h-5" />
        </div>
        <h3 className="font-display text-2xl font-bold">{result.title}</h3>
      </div>
      <div className="space-y-6">
        {result.sections.map((section) => (
          <div key={section.heading}>
            <h4 className="mb-2 font-display text-lg font-semibold text-accent-green">{section.heading}</h4>
            <p className="whitespace-pre-line text-sm leading-relaxed text-ink-secondary">{section.body}</p>
          </div>
        ))}
      </div>
      <div className="mt-8 border-t border-fresh-border pt-6">
        <h4 className="mb-3 font-display text-sm font-semibold uppercase tracking-wider text-ink-secondary">
          {t('report.sources')}
        </h4>
        <ul className="space-y-2">
          {result.sources.map((source) => (
            <li key={source.number} className="flex items-start gap-2 text-sm">
              <span className="mt-0.5 text-accent-lime">[{source.number}]</span>
              <a
                href={source.url}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1 text-accent-green hover:underline"
              >
                {source.title}
                <ExternalLink className="w-3 h-3" />
              </a>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
