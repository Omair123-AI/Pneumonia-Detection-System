import { useEffect, useState } from 'react'

export default function ConfidenceBar({ label, value, color = 'blue', delay = 0 }) {
  const [width, setWidth] = useState(0)

  useEffect(() => {
    const t = setTimeout(() => setWidth(value), delay + 100)
    return () => clearTimeout(t)
  }, [value, delay])

  const colorMap = {
    blue:  { bar: 'bg-blue-500',  text: 'text-blue-400'  },
    green: { bar: 'bg-green-500', text: 'text-green-400' },
    red:   { bar: 'bg-red-500',   text: 'text-red-400'   },
  }
  const c = colorMap[color] || colorMap.blue

  return (
    <div className="space-y-1.5">
      <div className="flex justify-between items-center">
        <span className="text-sm font-medium text-slate-300">{label}</span>
        <span className={`text-sm font-bold tabular-nums ${c.text}`}>{value.toFixed(1)}%</span>
      </div>
      <div className="h-3 bg-slate-700 rounded-full overflow-hidden">
        <div
          className={`h-full ${c.bar} rounded-full confidence-bar`}
          style={{ width: `${width}%` }}
        />
      </div>
    </div>
  )
}
