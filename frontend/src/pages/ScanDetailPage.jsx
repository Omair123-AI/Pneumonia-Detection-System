import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { ArrowLeft, Download, Loader2, AlertTriangle, CheckCircle2 } from 'lucide-react'
import { getScan, downloadReport, getImageUrl } from '../utils/api'
import ConfidenceBar from '../components/ConfidenceBar'
import { toast } from 'react-hot-toast'

export default function ScanDetailPage() {
  const { id }      = useParams()
  const navigate    = useNavigate()
  const [scan, setScan]       = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    getScan(id)
      .then(r => setScan(r.data))
      .catch(() => { toast.error('Scan not found.'); navigate('/history') })
      .finally(() => setLoading(false))
  }, [id])

  if (loading) return (
    <div className="flex items-center justify-center h-64">
      <Loader2 size={32} className="animate-spin text-blue-400" />
    </div>
  )
  if (!scan) return null

  const isPneumonia = scan.prediction === 'PNEUMONIA'

  return (
    <div className="max-w-4xl mx-auto space-y-6 animate-fade-in">
      {/* Back */}
      <button
        onClick={() => navigate(-1)}
        className="flex items-center gap-2 text-slate-400 hover:text-slate-100 text-sm transition-colors"
      >
        <ArrowLeft size={15} /> Back to History
      </button>

      {/* Header */}
      <div className="card">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-extrabold text-white">{scan.patient_name}</h1>
            <p className="text-slate-400 text-sm mt-0.5">
              {scan.patient_age ? `${scan.patient_age} yrs` : ''}
              {scan.patient_gender ? ` · ${scan.patient_gender}` : ''}
              {' · '}Scan #{String(scan.id).padStart(5, '0')}
              {' · '}{scan.scan_date}
            </p>
          </div>
          <a
            href={downloadReport(scan.id)}
            target="_blank" rel="noreferrer"
            className="btn-primary flex items-center gap-2 text-sm whitespace-nowrap"
          >
            <Download size={15} /> Download PDF Report
          </a>
        </div>
      </div>

      {/* Result */}
      <div className={`card flex items-center gap-5 ${
        isPneumonia ? 'border-red-500/30 bg-red-950/20' : 'border-green-500/30 bg-green-950/20'
      }`}>
        <div className={`w-16 h-16 rounded-2xl flex items-center justify-center flex-shrink-0 ${
          isPneumonia ? 'bg-red-500/20' : 'bg-green-500/20'
        }`}>
          {isPneumonia
            ? <AlertTriangle size={30} className="text-red-400" />
            : <CheckCircle2  size={30} className="text-green-400" />
          }
        </div>
        <div className="flex-1">
          <p className="text-xs font-semibold text-slate-500 uppercase tracking-widest mb-1">Diagnosis Result</p>
          <h2 className={`text-3xl font-extrabold ${isPneumonia ? 'text-red-400' : 'text-green-400'}`}>
            {isPneumonia ? 'Pneumonia Detected' : 'Normal'}
          </h2>
        </div>
        <div className="text-right">
          <p className="text-xs text-slate-500 uppercase tracking-wider mb-1">Confidence</p>
          <p className={`text-4xl font-extrabold tabular-nums ${isPneumonia ? 'text-red-400' : 'text-green-400'}`}>
            {scan.confidence}%
          </p>
        </div>
      </div>

      <div className="grid md:grid-cols-2 gap-6">
        {/* Confidence */}
        <div className="card space-y-4">
          <h2 className="font-semibold text-slate-200">Probability Breakdown</h2>
          <ConfidenceBar label="Pneumonia" value={scan.pneumonia_prob} color="red"   delay={0}   />
          <ConfidenceBar label="Normal"    value={scan.normal_prob}    color="green" delay={150} />
        </div>

        {/* AI Summary */}
        <div className="card">
          <h2 className="font-semibold text-slate-200 mb-3">AI Medical Summary</h2>
          <p className="text-sm text-slate-300 leading-relaxed">{scan.ai_summary}</p>
        </div>
      </div>

      {/* Images */}
      <div className="card">
        <h2 className="font-semibold text-slate-200 mb-4">Radiograph Images</h2>
        <div className="grid grid-cols-2 gap-4">
          <div className="space-y-2">
            <p className="label">Original X-Ray</p>
            <div className="rounded-xl overflow-hidden bg-slate-900 aspect-square">
              <img
                src={getImageUrl(scan.image_path)}
                alt="Original X-Ray"
                className="w-full h-full object-contain"
              />
            </div>
          </div>
          {scan.gradcam_path && (
            <div className="space-y-2">
              <p className="label">Grad-CAM Heatmap</p>
              <div className="rounded-xl overflow-hidden bg-slate-900 aspect-square">
                <img
                  src={getImageUrl(scan.gradcam_path)}
                  alt="Grad-CAM"
                  className="w-full h-full object-contain"
                />
              </div>
              <p className="text-xs text-slate-500">
                Highlighted regions indicate areas the model focused on for diagnosis.
              </p>
            </div>
          )}
        </div>
      </div>

      {/* Disclaimer */}
      <div className="bg-amber-950/20 border border-amber-500/20 rounded-xl p-4">
        <p className="text-xs text-amber-400/80">
          <span className="font-semibold">Disclaimer:</span> This AI analysis is for informational and educational purposes only.
          It does not constitute medical advice. Always consult a qualified healthcare professional for diagnosis and treatment.
        </p>
      </div>
    </div>
  )
}
