import { useState, useEffect } from 'react'
import { strategiesApi, scenariosApi, analysisApi, explainabilityApi } from '../services/api'
import { MessageSquare, Loader2 } from 'lucide-react'

export default function ExplainabilityView() {
  const [strategies, setStrategies] = useState([])
  const [scenarios, setScenarios] = useState([])
  const [scenarioId, setScenarioId] = useState('')
  const [strategyIds, setStrategyIds] = useState([])
  const [lastResult, setLastResult] = useState(null)
  const [explanation, setExplanation] = useState(null)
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

  const runAnalysisAndExplain = async () => {
    if (!scenarioId || strategyIds.length === 0) {
      setError('Select a scenario and at least one strategy.')
      return
    }
    setError(null)
    setLoading(true)
    setExplanation(null)
    try {
      const fullResult = await analysisApi.full({
        scenario_id: scenarioId,
        strategy_ids: strategyIds,
      })
      setLastResult(fullResult)
      const scenario = scenarios.find((c) => c.id === scenarioId)
      const scenarioSummary = scenario
        ? `${scenario.name}: regulatory ${scenario.regulatory_pressure}, sentiment ${scenario.public_sentiment}${scenario.regional_context ? `, region ${scenario.regional_context}` : ''}. Weights: ${JSON.stringify(scenario.criteria_weights || {})}`
        : 'No scenario summary.'
      const analysisResult = {
        recommended_strategy_id: fullResult.recommended_strategy_id,
        recommended_weights: fullResult.recommended_weights,
        strategy_ids: fullResult.strategy_ids,
        mcdm_rankings: fullResult.mcdm?.rankings || [],
        optimization: fullResult.optimization ? {
          optimal_weights: fullResult.optimization.optimal_weights,
          objective_value: fullResult.optimization.objective_value,
          status: fullResult.optimization.status,
        } : null,
        game_theory: fullResult.game_theory ? {
          maximin_value: fullResult.game_theory.maximin_value,
          maximin_strategy_index: fullResult.game_theory.maximin_strategy_index,
          interpretation: fullResult.game_theory.interpretation,
        } : null,
      }
      const explainRes = await explainabilityApi.groq({
        analysis_result: analysisResult,
        scenario_summary: scenarioSummary,
        question: 'Why was this strategy chosen and what are the trade-offs and risks of alternatives?',
      })
      setExplanation(explainRes)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  const toggleStrategy = (id) => {
    setStrategyIds((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]
    )
  }

  return (
    <div>
      <header className="mb-8">
        <h1 className="text-2xl font-bold text-slate-100">Explainability</h1>
        <p className="text-slate-400 mt-1">Human-readable explanations of recommendations via Groq LLM (reasoning only).</p>
      </header>

      <section className="mb-8 p-6 rounded-xl bg-slate-900/60 border border-slate-800">
        <h2 className="text-lg font-semibold text-slate-200 mb-4">Generate explanation</h2>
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
              {scenarios.map((s) => (
                <option key={s.id} value={s.id}>{s.name}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-400 mb-2">Strategies</label>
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
          onClick={runAnalysisAndExplain}
          disabled={loading}
          className="mt-4 flex items-center gap-2 px-4 py-2 rounded-lg bg-gov-500 text-white font-medium hover:bg-gov-600 disabled:opacity-50"
        >
          {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : <MessageSquare className="w-4 h-4" />}
          {loading ? 'Running analysis & Groq…' : 'Run analysis & get explanation'}
        </button>
      </section>

      {explanation && (
        <section className="p-6 rounded-xl bg-slate-900/60 border border-slate-800">
          <h2 className="text-lg font-semibold text-slate-200 mb-4 flex items-center gap-2">
            <MessageSquare className="w-5 h-5 text-gov-400" />
            Explanation (Groq)
          </h2>
          <div className="prose prose-invert prose-sm max-w-none">
            <div className="text-slate-300 whitespace-pre-wrap rounded-lg bg-slate-800/50 p-4 border border-slate-700">
              {explanation.explanation}
            </div>
            {explanation.trade_offs && (
              <div className="mt-4">
                <h3 className="text-slate-400 font-medium mb-2">Trade-offs</h3>
                <p className="text-slate-400 text-sm whitespace-pre-wrap">{explanation.trade_offs}</p>
              </div>
            )}
            {explanation.risks_alternatives && (
              <div className="mt-4">
                <h3 className="text-slate-400 font-medium mb-2">Risks of alternatives</h3>
                <p className="text-slate-400 text-sm whitespace-pre-wrap">{explanation.risks_alternatives}</p>
              </div>
            )}
          </div>
          <p className="text-slate-500 text-xs mt-4">Model: {explanation.model_used}</p>
        </section>
      )}
    </div>
  )
}
