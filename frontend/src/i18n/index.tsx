import { createContext, useContext, useState, useCallback, type ReactNode } from 'react';

export type Lang = 'en' | 'zh';

// ─── Translation dictionary ────────────────────────────────────
const dict = {
  en: {
    // Navbar
    'nav.dashboard': 'Dashboard',
    'nav.toggleMenu': 'Toggle menu',

    // Hero
    'hero.badge': 'LangGraph + Deep Agents',
    'hero.title1': 'Deep research,',
    'hero.title2': 'delegated to agents',
    'hero.subtitle':
      'A front-end companion for the official Deep Research example. Watch a team of specialized agents plan, search, think, and synthesize a polished report.',
    'hero.ctaPrimary': 'Enter Dashboard',
    'hero.ctaSecondary': 'Meet the team',

    // FeatureGrid
    'feature.title': 'How it works',
    'feature.subtitle': 'A 4-step workflow powered by a coordinated agent team.',
    'feature.plan': 'Plan',
    'feature.planDesc': 'Break the request into focused TODOs and save it to /research_request.md.',
    'feature.research': 'Research',
    'feature.researchDesc':
      'Delegate searches to sub-agents that discover sources with Tavily and fetch full content.',
    'feature.think': 'Think',
    'feature.thinkDesc':
      'After each search, the Think Tool reflects on findings and decides the next move.',
    'feature.report': 'Report',
    'feature.reportDesc': 'Synthesize everything into a comprehensive final report with unified citations.',

    // Footer
    'footer.text': 'Built on top of the official Deep Research agent example.',
    'footer.deepagents': 'deepagents',
    'footer.course': 'Course',

    // Dashboard sidebar
    'dash.menu': 'Menu',
    'dash.overview': 'Overview',
    'dash.research': 'Research',
    'dash.team': 'Team',
    'dash.resources': 'Resources',
    'dash.backHome': 'Back to Home',

    // Dashboard overview
    'overview.welcome': 'Welcome back',
    'overview.welcomeDesc':
      'Your agent team is ready. Start a new research session or review past reports below.',
    'overview.startResearch': 'Start new research',
    'overview.statRuns': 'Research Runs',
    'overview.statAgents': 'Active Agents',
    'overview.statReports': 'Reports Generated',
    'overview.statCompletion': 'Avg. Completion',
    'overview.recentActivity': 'Recent Activity',
    'overview.agentStatus': 'Agent Status',
    'overview.done': 'Done',
    'overview.running': 'Running',
    'overview.idle': 'idle',
    'overview.active': 'active',

    // Activity items
    'activity.0': 'Agentic AI landscape report',
    'activity.1': 'Quantum computing advances',
    'activity.2': 'Climate tech funding trends',
    'activity.3': 'LLM benchmarking methods',

    // Research interface
    'research.badge': 'Research Console',
    'research.title': 'Ask anything. Let the team investigate.',
    'research.subtitle':
      'For this demo the workflow is simulated. Connect the backend to run real agent research.',
    'research.placeholder': 'e.g., What are the latest advances in agentic AI?',
    'research.run': 'Run Research',
    'research.running': 'Researching...',
    'research.progress': 'Research progress',
    'research.reset': 'Reset',

    // Steps
    'step.plan.label': 'Plan',
    'step.plan.desc': 'Create TODOs and save the research request.',
    'step.delegate.label': 'Delegate',
    'step.delegate.desc': 'Spawn focused research sub-agents.',
    'step.search.label': 'Search',
    'step.search.desc': 'Run Tavily web searches and fetch sources.',
    'step.think.label': 'Think',
    'step.think.desc': 'Reflect on findings and decide next steps.',
    'step.synthesize.label': 'Synthesize',
    'step.synthesize.desc': 'Consolidate citations and findings.',
    'step.report.label': 'Report',
    'step.report.desc': 'Write the final report to /final_report.md.',

    // Report
    'report.sources': 'Sources',

    // TeamGrid
    'team.badge': 'The Crew',
    'team.title1': 'Meet your',
    'team.title2': 'agent team',
    'team.subtitle':
      'Every member has a specialized role. Together they plan, search, think, and write a polished research report.',

    // Agent roles
    'role.director': 'Director',
    'role.scout': 'Scout',
    'role.navigator': 'Navigator',
    'role.strategist': 'Strategist',
    'role.editor': 'Editor',
    'role.verifier': 'Verifier',
    'role.condenser': 'Condenser',
    'role.linguist': 'Linguist',
    'role.analyst': 'Analyst',
    'role.librarian': 'Librarian',
    'role.critic': 'Critic',
    'role.designer': 'Designer',

    // Agent taglines
    'agent.orchestrator.tagline': 'Plans & coordinates the research workflow.',
    'agent.researcher.tagline': 'Conducts focused web searches.',
    'agent.tavily.tagline': 'Discovers URLs & fetches content.',
    'agent.think.tagline': 'Reflects on findings & next steps.',
    'agent.synthesizer.tagline': 'Consolidates citations & structure.',
    'agent.factchecker.tagline': 'Verifies claims against sources.',
    'agent.summarizer.tagline': 'Condenses long texts into briefs.',
    'agent.translator.tagline': 'Handles multilingual content.',
    'agent.analyst.tagline': 'Extracts patterns from data.',
    'agent.archivist.tagline': 'Organizes & indexes references.',
    'agent.reviewer.tagline': 'Reviews report quality & tone.',
    'agent.formatter.tagline': 'Designs report layout & format.',

    // Resources
    'resources.title': 'Resources',
    'resources.subtitle': 'Links to docs, courses, and repositories behind the project.',
    'resources.0.title': 'Deep Research README',
    'resources.0.desc': 'Official example README with setup and usage instructions.',
    'resources.1.title': 'Deep Research Course',
    'resources.1.desc': 'Full LangChain Academy course on deep research with LangGraph.',
    'resources.2.title': 'LangGraph Local Server',
    'resources.2.desc': 'How to run a local LangGraph server with Studio.',
    'resources.3.title': 'deepagents',
    'resources.3.desc': 'The batteries-included agent harness powering the example.',
    'resources.4.title': 'deep-agents-ui',
    'resources.4.desc': 'A dedicated UI designed for deep agents.',
  },

  zh: {
    // Navbar
    'nav.dashboard': '控制台',
    'nav.toggleMenu': '切换菜单',

    // Hero
    'hero.badge': 'LangGraph + 深度智能体',
    'hero.title1': '深度研究，',
    'hero.title2': '交给智能体完成',
    'hero.subtitle':
      '官方 Deep Research 示例的前端伴侣。观看一支专业智能体团队，从规划、搜索、思考到综合，输出一份精炼报告。',
    'hero.ctaPrimary': '进入控制台',
    'hero.ctaSecondary': '了解团队',

    // FeatureGrid
    'feature.title': '工作原理',
    'feature.subtitle': '由协作智能体团队驱动的四步工作流。',
    'feature.plan': '规划',
    'feature.planDesc': '将请求拆分为聚焦的待办事项，保存到 /research_request.md。',
    'feature.research': '搜索',
    'feature.researchDesc': '委托子智能体发现 Tavily 来源并获取完整内容。',
    'feature.think': '思考',
    'feature.thinkDesc': '每次搜索后，思考工具反思发现并决定下一步行动。',
    'feature.report': '报告',
    'feature.reportDesc': '将所有内容综合为一份带统一引用的完整最终报告。',

    // Footer
    'footer.text': '基于官方 Deep Research 智能体示例构建。',
    'footer.deepagents': 'deepagents',
    'footer.course': '课程',

    // Dashboard sidebar
    'dash.menu': '菜单',
    'dash.overview': '概览',
    'dash.research': '研究',
    'dash.team': '团队',
    'dash.resources': '资源',
    'dash.backHome': '返回首页',

    // Dashboard overview
    'overview.welcome': '欢迎回来',
    'overview.welcomeDesc': '你的智能体团队已就绪。开启新的研究会话或查看过往报告。',
    'overview.startResearch': '开始新研究',
    'overview.statRuns': '研究次数',
    'overview.statAgents': '活跃智能体',
    'overview.statReports': '已生成报告',
    'overview.statCompletion': '平均完成率',
    'overview.recentActivity': '最近活动',
    'overview.agentStatus': '智能体状态',
    'overview.done': '已完成',
    'overview.running': '进行中',
    'overview.idle': '空闲',
    'overview.active': '活跃',

    // Activity items
    'activity.0': '智能体 AI 领域报告',
    'activity.1': '量子计算进展',
    'activity.2': '气候科技融资趋势',
    'activity.3': 'LLM 基准测试方法',

    // Research interface
    'research.badge': '研究控制台',
    'research.title': '提出任何问题，让团队去调查。',
    'research.subtitle': '本演示的工作流是模拟的。连接后端以运行真实的智能体研究。',
    'research.placeholder': '例如：智能体 AI 有哪些最新进展？',
    'research.run': '运行研究',
    'research.running': '研究中...',
    'research.progress': '研究进度',
    'research.reset': '重置',

    // Steps
    'step.plan.label': '规划',
    'step.plan.desc': '创建待办事项并保存研究请求。',
    'step.delegate.label': '委派',
    'step.delegate.desc': '生成聚焦的子研究智能体。',
    'step.search.label': '搜索',
    'step.search.desc': '运行 Tavily 网络搜索并获取来源。',
    'step.think.label': '思考',
    'step.think.desc': '反思发现并决定下一步。',
    'step.synthesize.label': '综合',
    'step.synthesize.desc': '整合引用和发现。',
    'step.report.label': '报告',
    'step.report.desc': '将最终报告写入 /final_report.md。',

    // Report
    'report.sources': '来源',

    // TeamGrid
    'team.badge': '团队成员',
    'team.title1': '认识你的',
    'team.title2': '智能体团队',
    'team.subtitle':
      '每个成员都有专业角色。他们共同规划、搜索、思考，并撰写精炼的研究报告。',

    // Agent roles
    'role.director': '总监',
    'role.scout': '侦察员',
    'role.navigator': '导航员',
    'role.strategist': '策略师',
    'role.editor': '编辑',
    'role.verifier': '核查员',
    'role.condenser': '精简师',
    'role.linguist': '语言专家',
    'role.analyst': '分析师',
    'role.librarian': '档案管理员',
    'role.critic': '审稿人',
    'role.designer': '设计师',

    // Agent taglines
    'agent.orchestrator.tagline': '规划并协调研究流程。',
    'agent.researcher.tagline': '执行聚焦的网络搜索。',
    'agent.tavily.tagline': '发现链接并获取内容。',
    'agent.think.tagline': '反思发现并规划下一步。',
    'agent.synthesizer.tagline': '整合引用与报告结构。',
    'agent.factchecker.tagline': '对照来源核查事实。',
    'agent.summarizer.tagline': '将长文浓缩为摘要。',
    'agent.translator.tagline': '处理多语言内容。',
    'agent.analyst.tagline': '从数据中提取规律。',
    'agent.archivist.tagline': '组织并索引参考文献。',
    'agent.reviewer.tagline': '审阅报告质量与语调。',
    'agent.formatter.tagline': '设计报告版式与格式。',

    // Resources
    'resources.title': '资源',
    'resources.subtitle': '项目背后的文档、课程和仓库链接。',
    'resources.0.title': 'Deep Research 说明文档',
    'resources.0.desc': '官方示例 README，包含安装和使用说明。',
    'resources.1.title': 'Deep Research 课程',
    'resources.1.desc': 'LangChain 学院关于使用 LangGraph 进行深度研究的完整课程。',
    'resources.2.title': 'LangGraph 本地服务器',
    'resources.2.desc': '如何使用 Studio 运行本地 LangGraph 服务器。',
    'resources.3.title': 'deepagents',
    'resources.3.desc': '为示例提供支持的内置智能体框架。',
    'resources.4.title': 'deep-agents-ui',
    'resources.4.desc': '专为深度智能体设计的专用 UI。',
  },
} as const;

// ─── Context ───────────────────────────────────────────────────
interface LanguageContextValue {
  lang: Lang;
  setLang: (lang: Lang) => void;
  toggle: () => void;
  t: (key: string) => string;
}

const LanguageContext = createContext<LanguageContextValue | null>(null);

export function LanguageProvider({ children }: { children: ReactNode }) {
  const [lang, setLang] = useState<Lang>(() => {
    const saved = typeof localStorage !== 'undefined' ? localStorage.getItem('lang') : null;
    return (saved as Lang) || 'en';
  });

  const toggle = useCallback(() => {
    setLang((prev) => {
      const next = prev === 'en' ? 'zh' : 'en';
      try {
        localStorage.setItem('lang', next);
      } catch {
        // ignore
      }
      return next;
    });
  }, []);

  const handleSetLang = useCallback((l: Lang) => {
    setLang(l);
    try {
      localStorage.setItem('lang', l);
    } catch {
      // ignore
    }
  }, []);

  const t = useCallback(
    (key: string) => {
      const table = dict[lang] as Record<string, string>;
      return table[key] ?? key;
    },
    [lang]
  );

  return (
    <LanguageContext.Provider value={{ lang, setLang: handleSetLang, toggle, t }}>
      {children}
    </LanguageContext.Provider>
  );
}

export function useLang() {
  const ctx = useContext(LanguageContext);
  if (!ctx) throw new Error('useLang must be used within LanguageProvider');
  return ctx;
}
