import { AlertTriangle, CheckCircle2, Download, Eye } from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import ConfidenceBar from './ConfidenceBar'
import { downloadReport, getImageUrl } from '../utils/api'

export default function ResultCard({ result }) {
  const navigate     = useNavigate()
  const isPneumonia  = result.prediction === 'PNEUMONIA'

  return (
    <div className="card animate-slide-up space-y-5">
      {/* Result Header */}
      <div className={`rounded-xl p-5 flex items-center gap-4 ${
        isPneumonia ? 'bg-red-950/40 border border-red-500/30' : 'bg-green-950/40 border border-green-500/30'
      }`}>
        <div className={`w-14 h-14 rounded-xl flex items-center justify-center flex-shrink-0 ${
          isPneumonia ? 'bg-red-500/20' : 'bg-green-500/20'
        }`}>
          {isPneumonia
            ? <AlertTriangle size={28} className="text-red-400" />
            : <CheckCircle2  size={28} className="text-green-400" />
          }
        </div>
        <div>
          <p className="text-xs font-semibold text-slate-400 uppercase tracking-widest mb-0.5">
            AI Diagnosis
          </p>
          <h2 className={`text-2xl font-extrabold tracking-tight ${
            isPneumonia ? 'text-red-400' : 'text-green-400'
          }`}>
            {isPneumonia ? 'Pneumonia Detected' : 'Normal'}
          </h2>
          <p className="text-sm text-slate-400 mt-0.5">
            {result.scan_date} · {result.patient_name}
          </p>
        </div>
      </div>

      {/* Confidence Bars */}
      <div className="space-y-3">
        <h3 className="text-sm font-semibold text-slate-400 uppercase tracking-wider">
          Probability Breakdown
        </h3>
        <ConfidenceBar label="Pneumonia" value={result.pneumonia_prob} color="red"   delay={0}   />
        <ConfidenceBar label="Normal"    value={result.normal_prob}    color="green" delay={150} />
      </div>

      {/* X-Ray Images */}
      <div className="grid grid-cols-2 gap-3">
        <div className="space-y-1.5">
          <p className="label">Original X-Ray</p>
          <div className="rounded-xl overflow-hidden bg-slate-900 aspect-square">
            <img
              src={getImageUrl(result.image_path || '')}
              alt="X-Ray"
              className="w-full h-full object-contain"
              onError={e => { e.target.style.display = 'none' }}
            />
          </div>
        </div>
        {result.has_gradcam && (
          <div className="space-y-1.5">
            <p className="label">Grad-CAM Heatmap</p>
            <div className="rounded-xl overflow-hidden bg-slate-900 aspect-square">
              <img
                src={getImageUrl(`gradcam_${result.image_path || ''}`)}
                alt="Grad-CAM"
                className="w-full h-full object-contain"
                onError={e => { e.target.style.display = 'none' }}
              />
            </div>
          </div>
        )}
      </div>

      {/* AI Summary */}
      <div className="bg-slate-900/60 border border-slate-700 rounded-xl p-4">
        <p className="text-xs font-semibold text-blue-400 uppercase tracking-wider mb-2">
          AI Medical Summary
        </p>
        <p className="text-sm text-slate-300 leading-relaxed">{result.ai_summary}</p>
      </div>

      {/* Actions */}
      <div className="flex gap-3">
        <a
          href={downloadReport(result.scan_id)}
          target="_blank"
          rel="noreferrer"
          className="btn-primary flex items-center gap-2 text-sm"
        >
          <Download size={15} />
          Download PDF Report
        </a>
        <button
          onClick={() => navigate(`/history/${result.scan_id}`)}
          className="btn-secondary flex items-center gap-2 text-sm"
        >
          <Eye size={15} />
          View Full Details
        </button>
      </div>
    </div>
  )
}
