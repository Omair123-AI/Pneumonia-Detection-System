export default function StatCard({ label, value, icon: Icon, color = 'blue', sub }) {
  const colorMap = {
    blue:   { bg: 'bg-blue-500/15',  icon: 'text-blue-400',   val: 'text-blue-300'   },
    red:    { bg: 'bg-red-500/15',   icon: 'text-red-400',    val: 'text-red-300'    },
    green:  { bg: 'bg-green-500/15', icon: 'text-green-400',  val: 'text-green-300'  },
    purple: { bg: 'bg-purple-500/15',icon: 'text-purple-400', val: 'text-purple-300' },
  }
  const c = colorMap[color] || colorMap.blue

  return (
    <div className="card flex items-center gap-4">
      <div className={`w-12 h-12 rounded-xl ${c.bg} flex items-center justify-center flex-shrink-0`}>
        <Icon size={22} className={c.icon} />
      </div>
      <div>
        <p className="text-xs text-slate-500 font-medium uppercase tracking-wider">{label}</p>
        <p className={`text-2xl font-extrabold tabular-nums ${c.val}`}>{value}</p>
        {sub && <p className="text-xs text-slate-500 mt-0.5">{sub}</p>}
      </div>
    </div>
  )
}
