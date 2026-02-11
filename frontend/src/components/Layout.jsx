import { Link, useLocation } from 'react-router-dom'
import {
  LayoutDashboard,
  Shield,
  Layers,
  BarChart3,
  MessageSquare,
  History,
} from 'lucide-react'

const nav = [
  { path: '/', label: 'Dashboard', icon: LayoutDashboard },
  { path: '/strategies', label: 'Strategy Designer', icon: Shield },
  { path: '/scenarios', label: 'Scenario Simulator', icon: Layers },
  { path: '/analysis', label: 'Analysis Results', icon: BarChart3 },
  { path: '/explainability', label: 'Explainability', icon: MessageSquare },
  { path: '/audit', label: 'Audit History', icon: History },
]

export default function Layout({ children }) {
  const location = useLocation()
  return (
    <div className="min-h-screen flex">
      <aside className="w-56 bg-slate-900/80 border-r border-slate-800 flex flex-col fixed h-full">
        <div className="p-5 border-b border-slate-800">
          <Link to="/" className="flex items-center gap-2">
            <div className="w-9 h-9 rounded-lg bg-gov-500 flex items-center justify-center">
              <Shield className="w-5 h-5 text-white" />
            </div>
            <span className="font-semibold text-slate-100">AICoGOV</span>
          </Link>
          <p className="text-xs text-slate-500 mt-1">Content Governance Intelligence</p>
        </div>
        <nav className="flex-1 p-3 space-y-0.5">
          {nav.map(({ path, label, icon: Icon }) => {
            const active = location.pathname === path
            return (
              <Link
                key={path}
                to={path}
                className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                  active
                    ? 'bg-gov-500/20 text-gov-400 border border-gov-500/30'
                    : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/50'
                }`}
              >
                <Icon className="w-4 h-4 shrink-0" />
                {label}
              </Link>
            )
          })}
        </nav>
        <div className="p-3 border-t border-slate-800 text-xs text-slate-500">
          Role: Policy Analyst
        </div>
      </aside>
      <main className="flex-1 pl-56">
        <div className="p-6 max-w-6xl mx-auto">
          {children}
        </div>
      </main>
    </div>
  )
}
