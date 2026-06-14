import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { Toaster } from 'react-hot-toast'
import Navbar from './components/Navbar'
import UploadPage from './pages/UploadPage'
import DashboardPage from './pages/DashboardPage'
import HistoryPage from './pages/HistoryPage'
import ScanDetailPage from './pages/ScanDetailPage'

export default function App() {
  return (
    <BrowserRouter>
      <Toaster
        position="top-right"
        toastOptions={{
          style: { background: '#1e293b', color: '#f1f5f9', border: '1px solid #334155' },
          success: { iconTheme: { primary: '#22c55e', secondary: '#fff' } },
          error:   { iconTheme: { primary: '#ef4444', secondary: '#fff' } },
        }}
      />
      <div className="min-h-screen flex flex-col">
        <Navbar />
        <main className="flex-1 max-w-7xl mx-auto w-full px-4 py-8">
          <Routes>
            <Route path="/"         element={<Navigate to="/scan" replace />} />
            <Route path="/scan"     element={<UploadPage />} />
            <Route path="/dashboard" element={<DashboardPage />} />
            <Route path="/history"  element={<HistoryPage />} />
            <Route path="/history/:id" element={<ScanDetailPage />} />
          </Routes>
        </main>
        <footer className="text-center text-slate-600 text-xs py-4 border-t border-slate-800">
          PneumoniaScan AI — For educational purposes only. Not a substitute for medical advice.
        </footer>
      </div>
    </BrowserRouter>
  )
}
