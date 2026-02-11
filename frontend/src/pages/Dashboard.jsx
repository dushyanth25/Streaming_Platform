import { Link } from 'react-router-dom'
import { Shield, Layers, BarChart3, MessageSquare, History, ArrowRight } from 'lucide-react'

const cards = [
  {
    title: 'Strategy Designer',
    description: 'Define and manage censorship strategies (Open, Balanced, Strict).',
    href: '/strategies',
    icon: Shield,
    color: 'gov',
  },
  {
    title: 'Scenario Simulator',
    description: 'Build scenarios with regulatory pressure, sentiment, and criteria weights.',
    href: '/scenarios',
    icon: Layers,
    color: 'gov',
  },
  {
    title: 'Analysis Results',
    description: 'Run Game Theory, MCDM, and Optimization; view rankings and scores.',
    href: '/analysis',
    icon: BarChart3,
    color: 'gov',
  },
  {
    title: 'Explainability',
    description: 'Human-readable explanations of recommendations via Groq LLM.',
    href: '/explainability',
    icon: MessageSquare,
    color: 'gov',
  },
  {
    title: 'Audit History',
    description: 'View past decisions, scenarios, and explanations.',
    href: '/audit',
    icon: History,
    color: 'gov',
  },
]

export default function Dashboard() {
  return (
    <div>
      <header className="mb-10">
        <h1 className="text-3xl font-bold text-slate-100 tracking-tight">
          AICoGOV
        </h1>
        <p className="text-slate-400 mt-1 text-lg">
          Explainable AI-Driven Content Governance Intelligence Platform
        </p>
        <p className="text-slate-500 mt-3 max-w-2xl">
          Policy and governance decision support for streaming services. Model censorship as a strategic game,
          evaluate strategies with MCDM, optimize policy mix, and generate auditable explanations.
        </p>
      </header>

      <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
        {cards.map(({ title, description, href, icon: Icon }) => (
          <Link
            key={href}
            to={href}
            className="group block p-6 rounded-xl bg-slate-900/60 border border-slate-800 hover:border-gov-500/50 hover:bg-slate-900/80 transition-all"
          >
            <div className="flex items-start justify-between">
              <div className="w-11 h-11 rounded-lg bg-gov-500/20 flex items-center justify-center text-gov-400">
                <Icon className="w-5 h-5" />
              </div>
              <ArrowRight className="w-4 h-4 text-slate-500 group-hover:text-gov-400 group-hover:translate-x-1 transition-all" />
            </div>
            <h2 className="mt-4 font-semibold text-slate-100">{title}</h2>
            <p className="mt-2 text-sm text-slate-400">{description}</p>
          </Link>
        ))}
      </div>

      <section className="mt-12 p-6 rounded-xl bg-slate-900/40 border border-slate-800">
        <h2 className="text-lg font-semibold text-slate-200">Data flow</h2>
        <p className="text-slate-500 text-sm mt-2">
          Strategy & Scenario selection → Game Theory + MCDM + Optimization → Structured result →
          Groq explanation → Recommendation + reasoning → Stored in Audit log
        </p>
      </section>
    </div>
  )
}
