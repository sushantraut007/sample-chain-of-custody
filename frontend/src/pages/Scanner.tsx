import { useState, useEffect, useRef } from 'react'
import { useNavigate } from 'react-router-dom'
import { Html5Qrcode } from 'html5-qrcode'
import { Camera, X, Search } from 'lucide-react'

export default function Scanner() {
  const [isScanning, setIsScanning] = useState(false)
  const [error, setError] = useState('')
  const [manualId, setManualId] = useState('')
  const scannerRef = useRef<Html5Qrcode | null>(null)
  const navigate = useNavigate()

  useEffect(() => {
    return () => {
      if (scannerRef.current) {
        scannerRef.current.stop().catch(() => {})
      }
    }
  }, [])

  const startScanning = async () => {
    setError('')
    setIsScanning(true)

    try {
      scannerRef.current = new Html5Qrcode('qr-reader')
      await scannerRef.current.start(
        { facingMode: 'environment' },
        { fps: 10, qrbox: 250 },
        (decodedText) => {
          handleScan(decodedText)
        },
        () => {}
      )
    } catch (err) {
      setError('Could not access camera. Please grant permission.')
      setIsScanning(false)
    }
  }

  const stopScanning = async () => {
    if (scannerRef.current) {
      await scannerRef.current.stop()
    }
    setIsScanning(false)
  }

  const handleScan = (data: string) => {
    stopScanning()
    
    // Parse QR code data
    // Format: LIMS:sample_id|uuid|hash
    if (data.startsWith('LIMS:')) {
      const parts = data.substring(5).split('|')
      if (parts.length >= 1) {
        navigate(`/samples/${parts[0]}`)
        return
      }
    }
    
    // Try as plain sample ID
    navigate(`/samples/${data}`)
  }

  const handleManualSearch = (e: React.FormEvent) => {
    e.preventDefault()
    if (manualId.trim()) {
      navigate(`/samples/${manualId.trim()}`)
    }
  }

  return (
    <div className="max-w-lg mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">QR Scanner</h1>
        <p className="text-gray-500">Scan a sample QR code or enter ID manually</p>
      </div>

      {/* Scanner */}
      <div className="card">
        <div 
          id="qr-reader" 
          className={`w-full aspect-square bg-gray-100 rounded-lg overflow-hidden ${!isScanning ? 'hidden' : ''}`}
        />
        
        {!isScanning && (
          <div className="flex flex-col items-center justify-center py-12">
            <div className="w-20 h-20 bg-primary-100 rounded-full flex items-center justify-center mb-4">
              <Camera className="h-10 w-10 text-primary-600" />
            </div>
            <p className="text-gray-600 mb-4">Click to start scanning</p>
            <button onClick={startScanning} className="btn btn-primary">
              Start Scanner
            </button>
          </div>
        )}

        {isScanning && (
          <button 
            onClick={stopScanning} 
            className="w-full mt-4 btn btn-secondary flex items-center justify-center gap-2"
          >
            <X className="h-5 w-5" />
            Stop Scanner
          </button>
        )}

        {error && (
          <p className="text-red-600 text-center mt-4">{error}</p>
        )}
      </div>

      {/* Manual Entry */}
      <div className="card">
        <h2 className="text-lg font-semibold mb-4">Or enter Sample ID</h2>
        <form onSubmit={handleManualSearch} className="flex gap-2">
          <input
            type="text"
            value={manualId}
            onChange={(e) => setManualId(e.target.value)}
            className="input flex-1"
            placeholder="e.g., S-2024-00001"
          />
          <button type="submit" className="btn btn-primary">
            <Search className="h-5 w-5" />
          </button>
        </form>
      </div>
    </div>
  )
}
