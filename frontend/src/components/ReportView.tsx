import { FileText, ExternalLink, Clock, Award } from 'lucide-react';
import { ResearchResult } from '@/hooks/useResearch';
import { useLang } from '@/i18n';

/**
 * Minimal markdown → HTML renderer.
 * Handles: headings (##), bold (**), bullet lists (-), paragraphs.
 */
function renderMarkdown(md: string): string {
  if (!md) return '';
  const lines = md.split('\n');
  const html: string[] = [];
  let inList = false;

  const flush = () => {
    if (inList) {
      html.push('</ul>');
      inList = false;
    }
  };

  for (const raw of lines) {
    const line = raw.trim();

    if (!line) {
      flush();
      continue;
    }

    // Heading
    const h = line.match(/^(#{1,4})\s+(.+)$/);
    if (h) {
      flush();
      const level = Math.min(h[1].length, 4);
      const text = h[2]
        .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
        .replace(/`(.+?)`/g, '<code>$1</code>');
      html.push(`<h${level}>${text}</h${level}>`);
      continue;
    }

    // Bullet
    const bullet = line.match(/^[-*]\s+(.+)$/);
    if (bullet) {
      if (!inList) {
        html.push('<ul>');
        inList = true;
      }
      const text = bullet[1]
        .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
        .replace(/`(.+?)`/g, '<code>$1</code>');
      html.push(`<li>${text}</li>`);
      continue;
    }

    // Paragraph
    flush();
    const text = line
      .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
      .replace(/`(.+?)`/g, '<code>$1</code>');
    html.push(`<p>${text}</p>`);
  }

  flush();
  return html.join('');
}

export default function ReportView({ result }: { result: ResearchResult }) {
  const { t } = useLang();

  return (
    <div className="rounded-2xl border border-fresh-border bg-fresh-surface p-6 shadow-sm md:p-8">
      {/* Header */}
      <div className="mb-6 flex items-center gap-3">
        <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-accent-lime/15 text-accent-lime">
          <FileText className="w-5 h-5" />
        </div>
        <div className="flex-1">
          <h3 className="font-display text-2xl font-bold">{result.title}</h3>
          <div className="mt-1 flex flex-wrap items-center gap-4 text-xs text-ink-muted">
            {result.duration_seconds != null && (
              <span className="inline-flex items-center gap-1">
                <Clock className="w-3 h-3" />
                {Math.round(result.duration_seconds)}s
              </span>
            )}
            {result.quality_score != null && (
              <span className="inline-flex items-center gap-1">
                <Award className="w-3 h-3" />
                {result.quality_score}/100
              </span>
            )}
          </div>
        </div>
      </div>

      {/* Report body (markdown rendered) */}
      {result.report ? (
        <div
          className="report-body space-y-4 text-sm leading-relaxed text-ink-secondary"
          dangerouslySetInnerHTML={{ __html: renderMarkdown(result.report) }}
        />
      ) : (
        <p className="text-sm text-ink-muted">{t('report.empty') || 'No report content.'}</p>
      )}

      {/* Sources */}
      {result.sources.length > 0 && (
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
      )}
    </div>
  );
}
