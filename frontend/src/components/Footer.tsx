import { Github, ExternalLink } from 'lucide-react';
import { useLang } from '@/i18n';

export default function Footer() {
  const { t } = useLang();
  return (
    <footer className="border-t border-fresh-border bg-fresh-subtle/40">
      <div className="max-w-7xl mx-auto px-6 py-10 flex flex-col md:flex-row items-center justify-between gap-6">
        <p className="text-sm text-ink-secondary">{t('footer.text')}</p>
        <div className="flex items-center gap-6">
          <a
            href="https://github.com/langchain-ai/deepagents"
            target="_blank"
            rel="noreferrer"
            className="flex items-center gap-2 text-sm text-ink-secondary hover:text-accent-green transition-colors"
          >
            <Github className="w-4 h-4" />
            {t('footer.deepagents')}
          </a>
          <a
            href="https://academy.langchain.com/courses/deep-research-with-langgraph"
            target="_blank"
            rel="noreferrer"
            className="flex items-center gap-2 text-sm text-ink-secondary hover:text-accent-lime transition-colors"
          >
            <ExternalLink className="w-4 h-4" />
            {t('footer.course')}
          </a>
        </div>
      </div>
    </footer>
  );
}
