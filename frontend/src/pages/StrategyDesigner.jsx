import { useState, useEffect } from 'react'
import { strategiesApi } from '../services/api'
import { Plus, Pencil, Trash2, Shield } from 'lucide-react'

const CENSORSHIP_LEVELS = ['open', 'balanced', 'strict']

export default function StrategyDesigner() {
  const [strategies, setStrategies] = useState([])
  const [loading, setLoading] = useState(true)
  const [form, setForm] = useState({ name: '', description: '', censorship_level: 'balanced' })
  const [editingId, setEditingId] = useState(null)
  const [error, setError] = useState(null)

  const load = async () => {
    try {
      setLoading(true)
      const data = await strategiesApi.list()
      setStrategies(data)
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
    try {
      if (editingId) {
        await strategiesApi.update(editingId, form)
        setEditingId(null)
      } else {
        await strategiesApi.create(form)
      }
      setForm({ name: '', description: '', censorship_level: 'balanced' })
      load()
    } catch (e) {
      setError(e.message)
    }
  }

  const handleEdit = (s) => {
    setForm({ name: s.name, description: s.description, censorship_level: s.censorship_level })
    setEditingId(s.id)
  }

  const handleDelete = async (id) => {
    if (!confirm('Delete this strategy?')) return
    try {
      await strategiesApi.delete(id)
      load()
    } catch (e) {
      setError(e.message)
    }
  }

  return (
    <div>
      <header className="mb-8">
        <h1 className="text-2xl font-bold text-slate-100">Strategy Designer</h1>
        <p className="text-slate-400 mt-1">Create and manage censorship strategies.</p>
      </header>

      <div className="grid lg:grid-cols-2 gap-8">
        <section className="bg-slate-900/60 border border-slate-800 rounded-xl p-6">
          <h2 className="text-lg font-semibold text-slate-200 mb-4 flex items-center gap-2">
            <Plus className="w-4 h-4" />
            {editingId ? 'Edit strategy' : 'New strategy'}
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
                className="w-full px-4 py-2 rounded-lg bg-slate-800 border border-slate-700 text-slate-100 focus:border-gov-500 focus:ring-1 focus:ring-gov-500"
                placeholder="e.g. Open / Minimal Censorship"
                required
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-400 mb-1">Description</label>
              <textarea
                value={form.description}
                onChange={(e) => setForm((f) => ({ ...f, description: e.target.value }))}
                className="w-full px-4 py-2 rounded-lg bg-slate-800 border border-slate-700 text-slate-100 focus:border-gov-500 focus:ring-1 focus:ring-gov-500"
                rows={3}
                placeholder="Brief description of the strategy"
                required
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-400 mb-1">Censorship level</label>
              <select
                value={form.censorship_level}
                onChange={(e) => setForm((f) => ({ ...f, censorship_level: e.target.value }))}
                className="w-full px-4 py-2 rounded-lg bg-slate-800 border border-slate-700 text-slate-100 focus:border-gov-500"
              >
                {CENSORSHIP_LEVELS.map((l) => (
                  <option key={l} value={l}>{l}</option>
                ))}
              </select>
            </div>
            <div className="flex gap-2">
              <button
                type="submit"
                className="px-4 py-2 rounded-lg bg-gov-500 text-white font-medium hover:bg-gov-600"
              >
                {editingId ? 'Update' : 'Create'}
              </button>
              {editingId && (
                <button
                  type="button"
                  onClick={() => { setEditingId(null); setForm({ name: '', description: '', censorship_level: 'balanced' }); }}
                  className="px-4 py-2 rounded-lg border border-slate-600 text-slate-400 hover:text-slate-200"
                >
                  Cancel
                </button>
              )}
            </div>
          </form>
        </section>

        <section className="bg-slate-900/60 border border-slate-800 rounded-xl p-6">
          <h2 className="text-lg font-semibold text-slate-200 mb-4">Strategies</h2>
          {loading ? (
            <p className="text-slate-500">Loading…</p>
          ) : strategies.length === 0 ? (
            <p className="text-slate-500">No strategies yet. Create one to get started.</p>
          ) : (
            <ul className="space-y-3">
              {strategies.map((s) => (
                <li
                  key={s.id}
                  className="flex items-start justify-between p-4 rounded-lg bg-slate-800/50 border border-slate-700"
                >
                  <div className="flex items-start gap-3">
                    <div className="w-9 h-9 rounded-lg bg-gov-500/20 flex items-center justify-center shrink-0">
                      <Shield className="w-4 h-4 text-gov-400" />
                    </div>
                    <div>
                      <span className="font-medium text-slate-100">{s.name}</span>
                      <span className="ml-2 text-xs px-2 py-0.5 rounded bg-slate-700 text-slate-400">
                        {s.censorship_level}
                      </span>
                      <p className="text-sm text-slate-500 mt-1">{s.description}</p>
                    </div>
                  </div>
                  <div className="flex gap-2 shrink-0">
                    <button
                      onClick={() => handleEdit(s)}
                      className="p-2 rounded text-slate-400 hover:text-gov-400 hover:bg-gov-500/10"
                      title="Edit"
                    >
                      <Pencil className="w-4 h-4" />
                    </button>
                    <button
                      onClick={() => handleDelete(s.id)}
                      className="p-2 rounded text-slate-400 hover:text-red-400 hover:bg-red-500/10"
                      title="Delete"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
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
