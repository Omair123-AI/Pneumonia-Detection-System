import { useEffect, useState, useCallback } from 'react'
import { toast } from 'react-hot-toast'
import { Search, Loader2, ChevronLeft, ChevronRight } from 'lucide-react'
import { getHistory, deleteScan } from '../utils/api'
import ScanRow from '../components/ScanRow'

export default function HistoryPage() {
  const [scans,   setScans]   = useState([])
  const [loading, setLoading] = useState(true)
  const [search,  setSearch]  = useState('')
  const [query,   setQuery]   = useState('')
  const [page,    setPage]    = useState(1)
  const [meta,    setMeta]    = useState({ total: 0, pages: 1 })

  const fetchScans = useCallback(async (p = 1, q = query) => {
    setLoading(true)
    try {
      const { data } = await getHistory(p, q)
      setScans(data.scans)
      setMeta({ total: data.total, pages: data.pages })
      setPage(p)
    } catch {
      toast.error('Failed to load history.')
    } finally {
      setLoading(false)
    }
  }, [query])

  useEffect(() => { fetchScans(1, '') }, [])

  const handleSearch = e => {
    e.preventDefault()
    setQuery(search)
    fetchScans(1, search)
  }

  const handleDelete = async id => {
    if (!window.confirm('Delete this scan record?')) return
    try {
      await deleteScan(id)
      toast.success('Scan deleted.')
      fetchScans(page, query)
    } catch {
      toast.error('Delete failed.')
    }
  }

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-extrabold text-white tracking-tight">Scan History</h1>
          <p className="text-slate-400 mt-1">{meta.total} total records</p>
        </div>

        {/* Search */}
        <form onSubmit={handleSearch} className="flex gap-2">
          <div className="relative">
            <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" />
            <input
              type="text"
              className="input pl-9 w-64 py-2.5"
              placeholder="Search patient name…"
              value={search}
              onChange={e => setSearch(e.target.value)}
            />
          </div>
          <button type="submit" className="btn-primary py-2.5 px-4 text-sm">Search</button>
        </form>
      </div>

      <div className="card p-0 overflow-hidden">
        {loading ? (
          <div className="flex items-center justify-center h-48">
            <Loader2 size={28} className="animate-spin text-blue-400" />
          </div>
        ) : scans.length === 0 ? (
          <div className="text-center py-16 text-slate-500">
            <p className="text-lg font-medium">No scans found</p>
            <p className="text-sm mt-1">
              {query ? `No results for "${query}"` : 'Start by analyzing a chest X-Ray.'}
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-slate-700 bg-slate-900/50">
                  {['Patient', 'Date', 'Result', 'Confidence', 'Actions'].map(h => (
                    <th key={h} className="px-4 py-3 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">
                      {h}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {scans.map(s => (
                  <ScanRow key={s.id} scan={s} onDelete={handleDelete} />
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Pagination */}
      {meta.pages > 1 && (
        <div className="flex items-center justify-center gap-2">
          <button
            onClick={() => fetchScans(page - 1)}
            disabled={page <= 1}
            className="btn-secondary p-2 disabled:opacity-40"
          >
            <ChevronLeft size={16} />
          </button>
          {Array.from({ length: meta.pages }, (_, i) => i + 1).map(p => (
            <button
              key={p}
              onClick={() => fetchScans(p)}
              className={`w-9 h-9 rounded-lg text-sm font-medium transition-colors ${
                p === page
                  ? 'bg-blue-600 text-white'
                  : 'bg-slate-800 text-slate-400 hover:bg-slate-700'
              }`}
            >
              {p}
            </button>
          ))}
          <button
            onClick={() => fetchScans(page + 1)}
            disabled={page >= meta.pages}
            className="btn-secondary p-2 disabled:opacity-40"
          >
            <ChevronRight size={16} />
          </button>
        </div>
      )}
    </div>
  )
}
