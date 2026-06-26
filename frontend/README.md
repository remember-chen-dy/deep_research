# Deep Research Frontend

A React + TypeScript + Vite companion UI for the official [Deep Research](https://github.com/langchain-ai/deepagents/tree/main/examples/deep_research) agent example.

## Features

- **Home** — Hero section + the 4-step research workflow.
- **Research** — Submit a query and watch the simulated agent pipeline (Plan → Delegate → Search → Think → Synthesize → Report).
- **Team** — Meet the specialized agents behind the research.
- **Resources** — Links to docs, the LangChain Academy course, and the LangGraph server guide.

## Tech stack

- React 18 + TypeScript
- Vite
- Tailwind CSS
- GSAP + @gsap/react
- react-router-dom
- lucide-react

## Getting started

From the project root:

```bash
cd frontend
npm install
npm run dev
```

Then open http://localhost:5173.

## Connect to the real backend

The Research page currently simulates the agent workflow so the UI is runnable without API keys. To call the real LangGraph server:

1. Start the backend from `deep_research/`:

```bash
cd ../deep_research
uv sync
export ANTHROPIC_API_KEY=...
export TAVILY_API_KEY=...
export LANGSMITH_API_KEY=...
langgraph dev
```

2. Update `src/hooks/useResearch.ts` to stream results from `http://localhost:2024` (or the LangGraph server URL) instead of the mock function.

## Project structure

```
frontend/
├── src/
│   ├── components/   # Reusable UI components
│   ├── pages/        # Route-level pages
│   ├── hooks/        # Research state hook
│   ├── data/         # Agent team data
│   ├── lib/          # Utilities (cn helper)
│   ├── App.tsx       # Router + layout
│   └── main.tsx      # Entry point
├── index.html
├── package.json
├── tailwind.config.js
├── tsconfig.json
└── vite.config.ts
```
