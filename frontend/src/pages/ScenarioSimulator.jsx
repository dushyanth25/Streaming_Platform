import { useState, useEffect } from 'react'
import { scenariosApi } from '../services/api'
import { Plus, Pencil, Trash2, Layers } from 'lucide-react'

const REGULATORY = ['lenient', 'neutral', 'strict']
const SENTIMENT = ['negative', 'neutral', 'positive']

const defaultWeights = { revenue: 0.25, user_satisfaction: 0.25, legal_risk: 0.25, brand_reputation: 0.25 }

export default function ScenarioSimulator() {
  const [scenarios, setScenarios] = useState([])
  const [loading, setLoading] = useState(true)
  const [form, setForm] = useState({
    name: '',
    description: '',
    regulatory_pressure: 'neutral',
    public_sentiment: 'neutral',
    regional_context: '',
    criteria_weights: { ...defaultWeights },
  })
  const [editingId, setEditingId] = useState(null)
  const [error, setError] = useState(null)

  const load = async () => {
    try {
      setLoading(true)
      const data = await scenariosApi.list()
      setScenarios(data)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError(null)
    const payload = {
      ...form,
      criteria_weights: form.criteria_weights,
    }
    try {
      if (editingId) {
        await scenariosApi.update(editingId, payload)
        setEditingId(null)
      } else {
        await scenariosApi.create(payload)
      }
      setForm({
        name: '',
        description: '',
        regulatory_pressure: 'neutral',
        public_sentiment: 'neutral',
        regional_context: '',
        criteria_weights: { ...defaultWeights },
      })
      load()
    } catch (e) {
      setError(e.message)
    }
  }

  const handleEdit = (s) => {
    setForm({
      name: s.name,
      description: s.description || '',
      regulatory_pressure: s.regulatory_pressure || 'neutral',
      public_sentiment: s.public_sentiment || 'neutral',
      regional_context: s.regional_context || '',
      criteria_weights: s.criteria_weights || { ...defaultWeights },
    })
    setEditingId(s.id)
  }

  const handleDelete = async (id) => {
    if (!confirm('Delete this scenario?')) return
    try {
      await scenariosApi.delete(id)
      load()
    } catch (e) {
      setError(e.message)
    }
  }

  const setWeight = (key, value) => {
    const v = parseFloat(value)
    if (isNaN(v)) return
    setForm((f) => ({
      ...f,
      criteria_weights: { ...f.criteria_weights, [key]: Math.max(0, Math.min(1, v)) },
    }))
  }

  return (
    <div>
      <header className="mb-8">
        <h1 className="text-2xl font-bold text-slate-100">Scenario Simulator</h1>
        <p className="text-slate-400 mt-1">Create scenarios with regulatory pressure, sentiment, and criteria weights.</p>
      </header>

      <div className="grid lg:grid-cols-2 gap-8">
        <section className="bg-slate-900/60 border border-slate-800 rounded-xl p-6">
          <h2 className="text-lg font-semibold text-slate-200 mb-4 flex items-center gap-2">
            <Plus className="w-4 h-4" />
            {editingId ? 'Edit scenario' : 'New scenario'}
          </h2>
          {error && (
            <div className="mb-4 p-3 rounded-lg bg-red-500/10 text-red-400 text-sm">{error}</div>
          )}
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-slate-400 mb-1">Name</label>
              <input
                type="text"
                value={form.name}
                onChange={(e) => setForm((f) => ({ ...f, name: e.target.value }))}
                className="w-full px-4 py-2 rounded-lg bg-slate-800 border border-slate-700 text-slate-100"
                placeholder="e.g. EU Strict Regulation"
                required
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-400 mb-1">Description</label>
              <textarea
                value={form.description}
                onChange={(e) => setForm((f) => ({ ...f, description: e.target.value }))}
                className="w-full px-4 py-2 rounded-lg bg-slate-800 border border-slate-700 text-slate-100"
                rows={2}
                placeholder="Optional"
              />
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-slate-400 mb-1">Regulatory pressure</label>
                <select
                  value={form.regulatory_pressure}
                  onChange={(e) => setForm((f) => ({ ...f, regulatory_pressure: e.target.value }))}
                  className="w-full px-4 py-2 rounded-lg bg-slate-800 border border-slate-700 text-slate-100"
                >
                  {REGULATORY.map((r) => <option key={r} value={r}>{r}</option>)}
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-400 mb-1">Public sentiment</label>
                <select
                  value={form.public_sentiment}
                  onChange={(e) => setForm((f) => ({ ...f, public_sentiment: e.target.value }))}
                  className="w-full px-4 py-2 rounded-lg bg-slate-800 border border-slate-700 text-slate-100"
                >
                  {SENTIMENT.map((s) => <option key={s} value={s}>{s}</option>)}
                </select>
              </div>
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-400 mb-1">Regional context</label>
              <input
                type="text"
                value={form.regional_context}
                onChange={(e) => setForm((f) => ({ ...f, regional_context: e.target.value }))}
                className="w-full px-4 py-2 rounded-lg bg-slate-800 border border-slate-700 text-slate-100"
                placeholder="e.g. EU, APAC"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-400 mb-2">Criteria weights (0–1)</label>
              <div className="grid grid-cols-2 gap-2">
                {Object.entries(form.criteria_weights).map(([key, val]) => (
                  <div key={key} className="flex items-center gap-2">
                    <span className="text-slate-500 text-sm w-32 truncate">{key.replace('_', ' ')}</span>
                    <input
                      type="number"
                      min="0"
                      max="1"
                      step="0.05"
                      value={val}
                      onChange={(e) => setWeight(key, e.target.value)}
                      className="flex-1 px-2 py-1 rounded bg-slate-800 border border-slate-700 text-slate-100 text-sm"
                    />
                  </div>
                ))}
              </div>
            </div>
            <div className="flex gap-2">
              <button type="submit" className="px-4 py-2 rounded-lg bg-gov-500 text-white font-medium hover:bg-gov-600">
                {editingId ? 'Update' : 'Create'}
              </button>
              {editingId && (
                <button
                  type="button"
                  onClick={() => { setEditingId(null); setForm({ name: '', description: '', regulatory_pressure: 'neutral', public_sentiment: 'neutral', regional_context: '', criteria_weights: { ...defaultWeights } }); }}
                  className="px-4 py-2 rounded-lg border border-slate-600 text-slate-400"
                >
                  Cancel
                </button>
              )}
            </div>
          </form>
        </section>

        <section className="bg-slate-900/60 border border-slate-800 rounded-xl p-6">
          <h2 className="text-lg font-semibold text-slate-200 mb-4">Scenarios</h2>
          {loading ? (
            <p className="text-slate-500">Loading…</p>
          ) : scenarios.length === 0 ? (
            <p className="text-slate-500">No scenarios yet.</p>
          ) : (
            <ul className="space-y-3">
              {scenarios.map((s) => (
                <li key={s.id} className="flex items-start justify-between p-4 rounded-lg bg-slate-800/50 border border-slate-700">
                  <div className="flex items-start gap-3">
                    <div className="w-9 h-9 rounded-lg bg-gov-500/20 flex items-center justify-center shrink-0">
                      <Layers className="w-4 h-4 text-gov-400" />
                    </div>
                    <div>
                      <span className="font-medium text-slate-100">{s.name}</span>
                      <span className="ml-2 text-xs px-2 py-0.5 rounded bg-slate-700 text-slate-400">
                        {s.regulatory_pressure} / {s.public_sentiment}
                      </span>
                      {s.regional_context && <p className="text-sm text-slate-500 mt-1">{s.regional_context}</p>}
                    </div>
                  </div>
                  <div className="flex gap-2 shrink-0">
                    <button onClick={() => handleEdit(s)} className="p-2 rounded text-slate-400 hover:text-gov-400" title="Edit"><Pencil className="w-4 h-4" /></button>
                    <button onClick={() => handleDelete(s.id)} className="p-2 rounded text-slate-400 hover:text-red-400" title="Delete"><Trash2 className="w-4 h-4" /></button>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>
    </div>
  )
}
