import { useEffect, useState } from 'react'
import { Activity, AlertTriangle, CheckCircle2, TrendingUp, Loader2 } from 'lucide-react'
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, Legend,
} from 'recharts'
import { getDashboard } from '../utils/api'
import StatCard from '../components/StatCard'
import ScanRow from '../components/ScanRow'
import { toast } from 'react-hot-toast'

const COLORS = ['#22c55e', '#ef4444']

export default function DashboardPage() {
  const [data,    setData]    = useState(null)
  const [loading, setLoading] = useState(true)

  const fetchData = async () => {
    try {
      const { data: d } = await getDashboard()
      setData(d)
    } catch {
      toast.error('Failed to load dashboard data.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchData() }, [])

  if (loading) return (
    <div className="flex items-center justify-center h-64">
      <Loader2 size={32} className="animate-spin text-blue-400" />
    </div>
  )

  if (!data) return null

  const pieData = [
    { name: 'Normal',    value: data.normal_cases },
    { name: 'Pneumonia', value: data.pneumonia_cases },
  ]

  return (
    <div className="space-y-8 animate-fade-in">
      <div>
        <h1 className="text-3xl font-extrabold text-white tracking-tight">Dashboard</h1>
        <p className="text-slate-400 mt-1">Overview of all scans and detection statistics.</p>
      </div>

      {/* Stats */}
      <div className="grid sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <StatCard label="Total Scans"     value={data.total_scans}     icon={Activity}       color="blue"   />
        <StatCard label="Pneumonia Cases" value={data.pneumonia_cases} icon={AlertTriangle}  color="red"    />
        <StatCard label="Normal Cases"    value={data.normal_cases}    icon={CheckCircle2}   color="green"  />
        <StatCard
          label="Avg Confidence"
          value={`${data.avg_confidence.toFixed(1)}%`}
          icon={TrendingUp}
          color="purple"
          sub="across all scans"
        />
      </div>

      {/* Charts */}
      <div className="grid lg:grid-cols-3 gap-6">
        {/* Bar chart — monthly trend */}
        <div className="lg:col-span-2 card">
          <h2 className="font-semibold text-slate-200 mb-5">Monthly Scan Trend</h2>
          {data.monthly_trend.some(m => m.count > 0) ? (
            <ResponsiveContainer width="100%" height={220}>
              <BarChart data={data.monthly_trend} barSize={28}>
                <XAxis dataKey="month" tick={{ fill: '#64748b', fontSize: 11 }} axisLine={false} tickLine={false} />
                <YAxis allowDecimals={false} tick={{ fill: '#64748b', fontSize: 11 }} axisLine={false} tickLine={false} />
                <Tooltip
                  contentStyle={{ background: '#1e293b', border: '1px solid #334155', borderRadius: 8, color: '#f1f5f9' }}
                  cursor={{ fill: 'rgba(59,130,246,0.08)' }}
                />
                <Bar dataKey="count" fill="#3b82f6" radius={[6, 6, 0, 0]} name="Scans" />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-[220px] flex items-center justify-center text-slate-600 text-sm">
              No scan data yet. Start analyzing X-rays!
            </div>
          )}
        </div>

        {/* Pie chart */}
        <div className="card">
          <h2 className="font-semibold text-slate-200 mb-5">Case Distribution</h2>
          {data.total_scans > 0 ? (
            <ResponsiveContainer width="100%" height={220}>
              <PieChart>
                <Pie
                  data={pieData}
                  cx="50%" cy="50%"
                  innerRadius={55} outerRadius={85}
                  paddingAngle={4}
                  dataKey="value"
                >
                  {pieData.map((_, i) => (
                    <Cell key={i} fill={COLORS[i]} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{ background: '#1e293b', border: '1px solid #334155', borderRadius: 8, color: '#f1f5f9' }}
                />
                <Legend
                  formatter={v => <span style={{ color: '#94a3b8', fontSize: 12 }}>{v}</span>}
                />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-[220px] flex items-center justify-center text-slate-600 text-sm">
              No data yet.
            </div>
          )}
        </div>
      </div>

      {/* Recent scans */}
      <div className="card">
        <h2 className="font-semibold text-slate-200 mb-4">Recent Scans</h2>
        {data.recent_scans.length === 0 ? (
          <p className="text-slate-500 text-sm text-center py-8">No scans yet.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-slate-700">
                  {['Patient', 'Date', 'Result', 'Confidence', 'Actions'].map(h => (
                    <th key={h} className="px-4 py-3 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">
                      {h}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {data.recent_scans.map(s => (
                  <ScanRow key={s.id} scan={s} onDelete={() => {}} />
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  )
}
