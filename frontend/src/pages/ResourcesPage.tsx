import { ExternalLink, BookOpen, GraduationCap, Github, Server, LayoutTemplate } from 'lucide-react';
import { useLang } from '@/i18n';

export default function ResourcesPage() {
  const { t } = useLang();

  const resources = [
    { icon: BookOpen, title: t('resources.0.title'), desc: t('resources.0.desc'), href: 'https://github.com/langchain-ai/deepagents/tree/main/examples/deep_research' },
    { icon: GraduationCap, title: t('resources.1.title'), desc: t('resources.1.desc'), href: 'https://academy.langchain.com/courses/deep-research-with-langgraph' },
    { icon: Server, title: t('resources.2.title'), desc: t('resources.2.desc'), href: 'https://langchain-ai.github.io/langgraph/tutorials/langgraph-platform/local-server/' },
    { icon: Github, title: t('resources.3.title'), desc: t('resources.3.desc'), href: 'https://github.com/langchain-ai/deepagents' },
    { icon: LayoutTemplate, title: t('resources.4.title'), desc: t('resources.4.desc'), href: 'https://github.com/langchain-ai/deep-agents-ui' },
  ];

  return (
    <section className="py-20 px-6">
      <div className="max-w-5xl mx-auto">
        <div className="mb-12 text-center">
          <h2 className="font-display text-3xl font-bold md:text-4xl">{t('resources.title')}</h2>
          <p className="mt-3 text-ink-secondary">{t('resources.subtitle')}</p>
        </div>
        <div className="grid gap-4 md:grid-cols-2">
          {resources.map(({ icon: Icon, title, desc, href }) => (
            <a
              key={title}
              href={href}
              target="_blank"
              rel="noreferrer"
              className="group flex gap-4 rounded-2xl border border-fresh-border bg-fresh-surface p-5 shadow-sm transition-all hover:border-accent-green/30 hover:bg-fresh-subtle/40 hover:shadow-md"
            >
              <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-fresh-subtle text-accent-green transition-colors group-hover:bg-accent-green group-hover:text-white">
                <Icon className="w-5 h-5" />
              </div>
              <div>
                <h3 className="flex items-center gap-2 font-display text-lg font-semibold">
                  {title}
                  <ExternalLink className="w-3.5 h-3.5 text-ink-muted opacity-0 transition-opacity group-hover:opacity-100" />
                </h3>
                <p className="mt-1 text-sm text-ink-secondary">{desc}</p>
              </div>
            </a>
          ))}
        </div>
      </div>
    </section>
  );
}
