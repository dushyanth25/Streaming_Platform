import { useState, useEffect } from 'react'
import { auditApi } from '../services/api'
import { History, FileText } from 'lucide-react'

export default function AuditHistory() {
  const [logs, setLogs] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    auditApi.list(100)
      .then(setLogs)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }, [])

  const formatDate = (ts) => {
    if (!ts) return '—'
    try {
      const d = new Date(ts)
      return d.toLocaleString()
    } catch {
      return ts
    }
  }

  return (
    <div>
      <header className="mb-8">
        <h1 className="text-2xl font-bold text-slate-100">Audit History</h1>
        <p className="text-slate-400 mt-1">Past decisions, scenarios, and explanations.</p>
      </header>

      {error && (
        <div className="mb-6 p-4 rounded-xl bg-red-500/10 text-red-400">{error}</div>
      )}

      {loading ? (
        <p className="text-slate-500">Loading…</p>
      ) : logs.length === 0 ? (
        <div className="p-8 rounded-xl bg-slate-900/60 border border-slate-800 text-center text-slate-500">
          No audit entries yet. Run a full analysis to create one.
        </div>
      ) : (
        <ul className="space-y-4">
          {logs.map((entry) => (
            <li
              key={entry.id}
              className="p-6 rounded-xl bg-slate-900/60 border border-slate-800 hover:border-slate-700 transition-colors"
            >
              <div className="flex items-start gap-4">
                <div className="w-10 h-10 rounded-lg bg-gov-500/20 flex items-center justify-center shrink-0">
                  <History className="w-5 h-5 text-gov-400" />
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 flex-wrap">
                    <span className="font-medium text-slate-200">{entry.action}</span>
                    <span className="text-xs text-slate-500">{formatDate(entry.timestamp)}</span>
                    {entry.user_role && (
                      <span className="text-xs px-2 py-0.5 rounded bg-slate-700 text-slate-400">{entry.user_role}</span>
                    )}
                  </div>
                  {entry.scenario_name && (
                    <p className="text-slate-400 text-sm mt-1">Scenario: {entry.scenario_name}</p>
                  )}
                  {entry.strategy_ids?.length > 0 && (
                    <p className="text-slate-500 text-sm mt-0.5">Strategies: {entry.strategy_ids.join(', ')}</p>
                  )}
                  {entry.recommendation && (
                    <p className="text-gov-400 text-sm mt-1">Recommendation: {entry.recommendation}</p>
                  )}
                  {entry.explanation_snippet && (
                    <div className="mt-2 p-3 rounded-lg bg-slate-800/50 border border-slate-700">
                      <span className="text-xs text-slate-500 flex items-center gap-1">
                        <FileText className="w-3 h-3" />
                        Explanation snippet
                      </span>
                      <p className="text-slate-400 text-sm mt-1 line-clamp-2">{entry.explanation_snippet}</p>
                    </div>
                  )}
                  {entry.results_summary && Object.keys(entry.results_summary).length > 0 && (
                    <pre className="mt-2 text-xs text-slate-500 overflow-x-auto p-2 rounded bg-slate-800/50">
                      {JSON.stringify(entry.results_summary, null, 2)}
                    </pre>
                  )}
                </div>
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
