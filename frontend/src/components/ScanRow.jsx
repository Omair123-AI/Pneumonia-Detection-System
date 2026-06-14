import { useNavigate } from 'react-router-dom'
import { Trash2, Eye, Download, AlertTriangle, CheckCircle2 } from 'lucide-react'
import { downloadReport } from '../utils/api'

export default function ScanRow({ scan, onDelete }) {
  const navigate    = useNavigate()
  const isPneumonia = scan.prediction === 'PNEUMONIA'

  return (
    <tr className="border-b border-slate-800 hover:bg-slate-800/40 transition-colors">
      <td className="px-4 py-3">
        <div className="font-medium text-slate-100">{scan.patient_name}</div>
        {scan.patient_age && (
          <div className="text-xs text-slate-500">{scan.patient_age} yrs · {scan.patient_gender || '—'}</div>
        )}
      </td>
      <td className="px-4 py-3 text-sm text-slate-400">{scan.scan_date}</td>
      <td className="px-4 py-3">
        <span className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold ${
          isPneumonia
            ? 'bg-red-500/15 text-red-400 border border-red-500/25'
            : 'bg-green-500/15 text-green-400 border border-green-500/25'
        }`}>
          {isPneumonia ? <AlertTriangle size={11} /> : <CheckCircle2 size={11} />}
          {isPneumonia ? 'Pneumonia' : 'Normal'}
        </span>
      </td>
      <td className="px-4 py-3">
        <div className="flex items-center gap-2">
          <div className="w-20 h-1.5 bg-slate-700 rounded-full overflow-hidden">
            <div
              className={`h-full rounded-full ${isPneumonia ? 'bg-red-500' : 'bg-green-500'}`}
              style={{ width: `${scan.confidence}%` }}
            />
          </div>
          <span className="text-sm tabular-nums text-slate-300">{scan.confidence}%</span>
        </div>
      </td>
      <td className="px-4 py-3">
        <div className="flex items-center gap-1">
          <button
            onClick={() => navigate(`/history/${scan.id}`)}
            className="p-1.5 text-slate-400 hover:text-blue-400 hover:bg-blue-500/10 rounded-lg transition-colors"
            title="View Details"
          >
            <Eye size={15} />
          </button>
          <a
            href={downloadReport(scan.id)}
            target="_blank" rel="noreferrer"
            className="p-1.5 text-slate-400 hover:text-green-400 hover:bg-green-500/10 rounded-lg transition-colors"
            title="Download PDF"
          >
            <Download size={15} />
          </a>
          <button
            onClick={() => onDelete(scan.id)}
            className="p-1.5 text-slate-400 hover:text-red-400 hover:bg-red-500/10 rounded-lg transition-colors"
            title="Delete"
          >
            <Trash2 size={15} />
          </button>
        </div>
      </td>
    </tr>
  )
}
