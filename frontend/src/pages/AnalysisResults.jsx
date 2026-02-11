import { useState, useEffect } from 'react'
import { strategiesApi, scenariosApi, analysisApi } from '../services/api'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, Legend } from 'recharts'
import { Play, BarChart3 } from 'lucide-react'

const COLORS = ['#0c8ee6', '#36aaf5', '#7cc8fb', '#bae0fd']

export default function AnalysisResults() {
  const [strategies, setStrategies] = useState([])
  const [scenarios, setScenarios] = useState([])
  const [scenarioId, setScenarioId] = useState('')
  const [strategyIds, setStrategyIds] = useState([])
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  useEffect(() => {
    Promise.all([strategiesApi.list(), scenariosApi.list()]).then(([s, c]) => {
      setStrategies(s)
      setScenarios(c)
      if (c.length && !scenarioId) setScenarioId(c[0].id)
      if (s.length && strategyIds.length === 0) setStrategyIds(s.slice(0, 3).map((x) => x.id))
    }).catch((e) => setError(e.message))
  }, [])

  const runFull = async () => {
    if (!scenarioId || strategyIds.length === 0) {
      setError('Select a scenario and at least one strategy.')
      return
    }
    setError(null)
    setLoading(true)
    try {
      const res = await analysisApi.full({
        scenario_id: scenarioId,
        strategy_ids: strategyIds,
      })
      setResult(res)
    } catch (e) {
      setError(e.message)
      setResult(null)
    } finally {
      setLoading(false)
    }
  }

  const toggleStrategy = (id) => {
    setStrategyIds((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]
    )
  }

  const mcdmChartData = result?.mcdm?.rankings?.map((r) => ({
    name: strategies.find((s) => s.id === r.alternative)?.name || r.alternative.slice(0, 8),
    score: r.score,
    rank: r.rank,
  })) || []

  const optPieData = result?.optimization?.strategy_ids?.map((id, i) => ({
    name: strategies.find((s) => s.id === id)?.name || id.slice(0, 8),
    value: Math.round((result.optimization.optimal_weights[i] || 0) * 100),
  })).filter((d) => d.value > 0) || []

  return (
    <div>
      <header className="mb-8">
        <h1 className="text-2xl font-bold text-slate-100">Analysis Results</h1>
        <p className="text-slate-400 mt-1">Run Game Theory, MCDM, and Optimization; view rankings and scores.</p>
      </header>

      <section className="mb-8 p-6 rounded-xl bg-slate-900/60 border border-slate-800">
        <h2 className="text-lg font-semibold text-slate-200 mb-4">Run full analysis</h2>
        {error && (
          <div className="mb-4 p-3 rounded-lg bg-red-500/10 text-red-400 text-sm">{error}</div>
        )}
        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label className="block text-sm font-medium text-slate-400 mb-1">Scenario</label>
            <select
              value={scenarioId}
              onChange={(e) => setScenarioId(e.target.value)}
              className="w-full px-4 py-2 rounded-lg bg-slate-800 border border-slate-700 text-slate-100"
            >
              <option value="">Select scenario</option>
              {scenarios.map((s) => (
                <option key={s.id} value={s.id}>{s.name}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-400 mb-2">Strategies (select at least one)</label>
            <div className="flex flex-wrap gap-2">
              {strategies.map((s) => (
                <label key={s.id} className="flex items-center gap-2 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={strategyIds.includes(s.id)}
                    onChange={() => toggleStrategy(s.id)}
                    className="rounded border-slate-600 bg-slate-800 text-gov-500"
                  />
                  <span className="text-slate-300 text-sm">{s.name}</span>
                </label>
              ))}
            </div>
          </div>
        </div>
        <button
          onClick={runFull}
          disabled={loading}
          className="mt-4 flex items-center gap-2 px-4 py-2 rounded-lg bg-gov-500 text-white font-medium hover:bg-gov-600 disabled:opacity-50"
        >
          <Play className="w-4 h-4" />
          {loading ? 'Running…' : 'Run full analysis'}
        </button>
      </section>

      {result && (
        <>
          <section className="mb-8 p-6 rounded-xl bg-slate-900/60 border border-slate-800">
            <h2 className="text-lg font-semibold text-slate-200 mb-4 flex items-center gap-2">
              <BarChart3 className="w-5 h-5" />
              Recommendation
            </h2>
            <p className="text-slate-300">
              Recommended strategy: <strong className="text-gov-400">
                {strategies.find((s) => s.id === result.recommended_strategy_id)?.name || result.recommended_strategy_id}
              </strong>
            </p>
            <p className="text-slate-500 text-sm mt-2">
              Optimal mix (weights): {result.recommended_weights?.map((w, i) => (
                <span key={i} className="mr-2">
                  {strategies.find((s) => s.id === result.strategy_ids[i])?.name || result.strategy_ids[i]}: {(w * 100).toFixed(0)}%
                </span>
              ))}
            </p>
          </section>

          {result.mcdm && mcdmChartData.length > 0 && (
            <section className="mb-8 p-6 rounded-xl bg-slate-900/60 border border-slate-800">
              <h2 className="text-lg font-semibold text-slate-200 mb-4">MCDM rankings (WSM)</h2>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={mcdmChartData} layout="vertical" margin={{ left: 80 }}>
                    <XAxis type="number" domain={[0, 1]} stroke="#64748b" />
                    <YAxis type="category" dataKey="name" width={80} stroke="#64748b" />
                    <Tooltip contentStyle={{ backgroundColor: '#172033', border: '1px solid #334155' }} />
                    <Bar dataKey="score" fill="#0c8ee6" radius={[0, 4, 4, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </section>
          )}

          {result.optimization && optPieData.length > 0 && (
            <section className="mb-8 p-6 rounded-xl bg-slate-900/60 border border-slate-800">
              <h2 className="text-lg font-semibold text-slate-200 mb-4">Optimal strategy mix</h2>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={optPieData}
                      cx="50%"
                      cy="50%"
                      innerRadius={60}
                      outerRadius={90}
                      paddingAngle={2}
                      dataKey="value"
                      label={({ name, value }) => `${name} ${value}%`}
                    >
                      {optPieData.map((_, i) => (
                        <Cell key={i} fill={COLORS[i % COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip contentStyle={{ backgroundColor: '#172033', border: '1px solid #334155' }} />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </section>
          )}

          {result.game_theory && (
            <section className="mb-8 p-6 rounded-xl bg-slate-900/60 border border-slate-800">
              <h2 className="text-lg font-semibold text-slate-200 mb-4">Game Theory</h2>
              <p className="text-slate-400 text-sm whitespace-pre-wrap">{result.game_theory.interpretation}</p>
              <p className="text-slate-500 text-sm mt-2">
                Maximin value: {result.game_theory.maximin_value}; Strategy index: {result.game_theory.maximin_strategy_index + 1}
              </p>
            </section>
          )}
        </>
      )}
    </div>
  )
}
