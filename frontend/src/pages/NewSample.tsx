import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { useMutation } from '@tanstack/react-query'
import { samplesApi } from '../services/api'
import { ArrowLeft } from 'lucide-react'

const sampleTypes = ['blood', 'urine', 'tissue', 'swab', 'plasma', 'serum', 'saliva', 'other']

export default function NewSample() {
  const navigate = useNavigate()
  const [formData, setFormData] = useState({
    sample_type: 'blood',
    patient_id: '',
    project_id: '',
    collection_date: new Date().toISOString().slice(0, 16),
    expiry_date: '',
    storage_location: '',
    storage_conditions: '',
    container_type: '',
    volume: '',
    notes: ''
  })

  const createSample = useMutation({
    mutationFn: (data: any) => samplesApi.create(data),
    onSuccess: (response) => {
      navigate(`/samples/${response.data.sample_id}`)
    }
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    createSample.mutate({
      ...formData,
      collection_date: new Date(formData.collection_date).toISOString(),
      expiry_date: formData.expiry_date ? new Date(formData.expiry_date).toISOString() : null
    })
  }

  return (
    <div className="max-w-2xl mx-auto">
      <div className="flex items-center gap-4 mb-6">
        <Link to="/samples" className="p-2 hover:bg-gray-100 rounded-lg">
          <ArrowLeft className="h-5 w-5" />
        </Link>
        <div>
          <h1 className="text-2xl font-bold text-gray-900">New Sample</h1>
          <p className="text-gray-500">Register a new sample in the system</p>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="card space-y-6">
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="label">Sample Type *</label>
            <select
              value={formData.sample_type}
              onChange={(e) => setFormData({ ...formData, sample_type: e.target.value })}
              className="input"
              required
            >
              {sampleTypes.map(type => (
                <option key={type} value={type}>{type}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="label">Patient ID</label>
            <input
              type="text"
              value={formData.patient_id}
              onChange={(e) => setFormData({ ...formData, patient_id: e.target.value })}
              className="input"
              placeholder="e.g., P-12345"
            />
          </div>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="label">Collection Date *</label>
            <input
              type="datetime-local"
              value={formData.collection_date}
              onChange={(e) => setFormData({ ...formData, collection_date: e.target.value })}
              className="input"
              required
            />
          </div>
          <div>
            <label className="label">Expiry Date</label>
            <input
              type="datetime-local"
              value={formData.expiry_date}
              onChange={(e) => setFormData({ ...formData, expiry_date: e.target.value })}
              className="input"
            />
          </div>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="label">Storage Location</label>
            <input
              type="text"
              value={formData.storage_location}
              onChange={(e) => setFormData({ ...formData, storage_location: e.target.value })}
              className="input"
              placeholder="e.g., Freezer A-1"
            />
          </div>
          <div>
            <label className="label">Storage Conditions</label>
            <input
              type="text"
              value={formData.storage_conditions}
              onChange={(e) => setFormData({ ...formData, storage_conditions: e.target.value })}
              className="input"
              placeholder="e.g., -80°C"
            />
          </div>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="label">Container Type</label>
            <input
              type="text"
              value={formData.container_type}
              onChange={(e) => setFormData({ ...formData, container_type: e.target.value })}
              className="input"
              placeholder="e.g., Cryovial"
            />
          </div>
          <div>
            <label className="label">Volume</label>
            <input
              type="text"
              value={formData.volume}
              onChange={(e) => setFormData({ ...formData, volume: e.target.value })}
              className="input"
              placeholder="e.g., 5 mL"
            />
          </div>
        </div>

        <div>
          <label className="label">Project ID</label>
          <input
            type="text"
            value={formData.project_id}
            onChange={(e) => setFormData({ ...formData, project_id: e.target.value })}
            className="input"
            placeholder="e.g., STUDY-001"
          />
        </div>

        <div>
          <label className="label">Notes</label>
          <textarea
            value={formData.notes}
            onChange={(e) => setFormData({ ...formData, notes: e.target.value })}
            className="input"
            rows={3}
            placeholder="Additional notes..."
          />
        </div>

        <div className="flex gap-3 pt-4 border-t">
          <button type="submit" className="btn btn-primary" disabled={createSample.isPending}>
            {createSample.isPending ? 'Creating...' : 'Create Sample'}
          </button>
          <Link to="/samples" className="btn btn-secondary">Cancel</Link>
        </div>
      </form>
    </div>
  )
}
