import { useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { toast } from 'react-hot-toast'
import { Upload, X, CloudUpload, Loader2, User, Calendar } from 'lucide-react'
import { predictXRay } from '../utils/api'
import ResultCard from '../components/ResultCard'

export default function UploadPage() {
  const [file,     setFile]     = useState(null)
  const [preview,  setPreview]  = useState(null)
  const [loading,  setLoading]  = useState(false)
  const [progress, setProgress] = useState(0)
  const [result,   setResult]   = useState(null)
  const [form,     setForm]     = useState({ name: '', age: '', gender: '' })

  const onDrop = useCallback(accepted => {
    const f = accepted[0]
    if (!f) return
    setFile(f)
    setPreview(URL.createObjectURL(f))
    setResult(null)
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'image/*': ['.jpg', '.jpeg', '.png'] },
    maxFiles: 1,
    maxSize: 16 * 1024 * 1024,
    onDropRejected: () => toast.error('Invalid file. Use JPG/PNG under 16MB.'),
  })

  const clearFile = () => { setFile(null); setPreview(null); setResult(null) }

  const handleSubmit = async () => {
    if (!file)        return toast.error('Please select an X-Ray image first.')
    if (!form.name.trim()) return toast.error('Please enter the patient name.')

    const fd = new FormData()
    fd.append('image',          file)
    fd.append('patient_name',   form.name.trim())
    fd.append('patient_age',    form.age)
    fd.append('patient_gender', form.gender)

    setLoading(true)
    setProgress(0)

    try {
      const { data } = await predictXRay(fd, setProgress)
      setResult(data)
      toast.success('Analysis complete!')
    } catch (err) {
      const msg = err.response?.data?.error || 'Prediction failed. Is the backend running?'
      toast.error(msg)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-5xl mx-auto space-y-8 animate-fade-in">
      {/* Page title */}
      <div>
        <h1 className="text-3xl font-extrabold text-white tracking-tight">Chest X-Ray Analysis</h1>
        <p className="text-slate-400 mt-1">Upload a chest X-Ray image for AI-powered pneumonia detection.</p>
      </div>

      <div className="grid lg:grid-cols-2 gap-8">
        {/* LEFT — Upload + Form */}
        <div className="space-y-5">
          {/* Dropzone */}
          <div
            {...getRootProps()}
            className={`relative border-2 border-dashed rounded-2xl p-8 text-center cursor-pointer
              transition-all duration-200 group
              ${isDragActive ? 'border-blue-400 bg-blue-500/10' : 'border-slate-600 hover:border-blue-500 hover:bg-slate-800/40'}
              ${file ? 'border-green-500/50 bg-green-500/5' : ''}`}
          >
            <input {...getInputProps()} />

            {preview ? (
              <div className="space-y-3">
                <img src={preview} alt="Preview" className="max-h-52 mx-auto rounded-xl object-contain" />
                <p className="text-sm text-slate-400 truncate">{file.name}</p>
                <button
                  type="button"
                  onClick={e => { e.stopPropagation(); clearFile() }}
                  className="inline-flex items-center gap-1.5 text-xs text-red-400 hover:text-red-300 bg-red-500/10 px-3 py-1.5 rounded-lg transition-colors"
                >
                  <X size={12} /> Remove
                </button>
              </div>
            ) : (
              <div className="space-y-3">
                <div className="w-16 h-16 bg-slate-700 group-hover:bg-blue-600/20 rounded-2xl flex items-center justify-center mx-auto transition-colors">
                  <CloudUpload size={28} className="text-slate-400 group-hover:text-blue-400 transition-colors" />
                </div>
                <div>
                  <p className="font-semibold text-slate-200">
                    {isDragActive ? 'Drop it here!' : 'Drag & drop your X-Ray'}
                  </p>
                  <p className="text-sm text-slate-500 mt-1">or click to browse · JPG, PNG · max 16MB</p>
                </div>
              </div>
            )}
          </div>

          {/* Patient Form */}
          <div className="card space-y-4">
            <h2 className="font-semibold text-slate-200 flex items-center gap-2">
              <User size={16} className="text-blue-400" /> Patient Information
            </h2>

            <div>
              <label className="label">Patient Name *</label>
              <input
                type="text"
                className="input"
                placeholder="e.g. Ahmed Ali"
                value={form.name}
                onChange={e => setForm(p => ({ ...p, name: e.target.value }))}
              />
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="label">Age</label>
                <input
                  type="number"
                  className="input"
                  placeholder="e.g. 35"
                  min="0" max="120"
                  value={form.age}
                  onChange={e => setForm(p => ({ ...p, age: e.target.value }))}
                />
              </div>
              <div>
                <label className="label">Gender</label>
                <select
                  className="input"
                  value={form.gender}
                  onChange={e => setForm(p => ({ ...p, gender: e.target.value }))}
                >
                  <option value="">Select</option>
                  <option value="Male">Male</option>
                  <option value="Female">Female</option>
                  <option value="Other">Other</option>
                </select>
              </div>
            </div>
          </div>

          {/* Submit */}
          <button
            onClick={handleSubmit}
            disabled={loading || !file}
            className="btn-primary w-full flex items-center justify-center gap-2 text-base py-4"
          >
            {loading ? (
              <>
                <Loader2 size={18} className="animate-spin" />
                Analyzing… {progress > 0 && progress < 100 ? `(${progress}%)` : ''}
              </>
            ) : (
              <>
                <Upload size={18} />
                Analyze X-Ray
              </>
            )}
          </button>

          {loading && (
            <div className="space-y-1.5">
              <div className="h-1.5 bg-slate-700 rounded-full overflow-hidden">
                <div
                  className="h-full bg-blue-500 rounded-full transition-all duration-300"
                  style={{ width: `${progress}%` }}
                />
              </div>
              <p className="text-xs text-slate-500 text-center">Running deep learning inference…</p>
            </div>
          )}
        </div>

        {/* RIGHT — Result or Placeholder */}
        <div>
          {result ? (
            <ResultCard result={result} />
          ) : (
            <div className="card h-full min-h-[420px] flex flex-col items-center justify-center text-center space-y-4 border-dashed">
              <div className="w-20 h-20 bg-slate-700/50 rounded-3xl flex items-center justify-center">
                <Calendar size={32} className="text-slate-500" />
              </div>
              <div>
                <p className="font-semibold text-slate-400">No analysis yet</p>
                <p className="text-sm text-slate-600 mt-1">
                  Upload an X-Ray and click <span className="text-blue-400">Analyze X-Ray</span> to get results.
                </p>
              </div>
              <div className="text-xs text-slate-600 space-y-1">
                <p>✦ Pneumonia / Normal classification</p>
                <p>✦ Confidence score with probability bars</p>
                <p>✦ Grad-CAM heatmap visualization</p>
                <p>✦ Downloadable PDF medical report</p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
