import { useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { samplesApi } from '../services/api'
import { 
  ArrowLeft, 
  QrCode, 
  FileText, 
  Plus,
  Clock,
  MapPin
} from 'lucide-react'

const eventTypes = [
  'collected', 'received', 'transferred', 'stored', 
  'retrieved', 'processing', 'analyzed', 'disposed'
]

export default function SampleDetail() {
  const { id } = useParams<{ id: string }>()
  const queryClient = useQueryClient()
  const [showEventForm, setShowEventForm] = useState(false)
  const [eventData, setEventData] = useState({
    event_type: 'transferred',
    to_location: '',
    reason: '',
    notes: ''
  })

  const { data: sample, isLoading } = useQuery({
    queryKey: ['sample', id],
    queryFn: () => samplesApi.get(id!).then(r => r.data)
  })

  const { data: chain } = useQuery({
    queryKey: ['chain', id],
    queryFn: () => samplesApi.getChain(id!).then(r => r.data)
  })

  const addEvent = useMutation({
    mutationFn: (data: any) => samplesApi.addEvent(id!, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['sample', id] })
      queryClient.invalidateQueries({ queryKey: ['chain', id] })
      setShowEventForm(false)
      setEventData({ event_type: 'transferred', to_location: '', reason: '', notes: '' })
    }
  })

  if (isLoading) {
    return <div className="flex items-center justify-center h-64">Loading...</div>
  }

  if (!sample) {
    return <div className="text-center py-12">Sample not found</div>
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Link to="/samples" className="p-2 hover:bg-gray-100 rounded-lg">
          <ArrowLeft className="h-5 w-5" />
        </Link>
        <div className="flex-1">
          <h1 className="text-2xl font-bold text-gray-900">{sample.sample_id}</h1>
          <p className="text-gray-500">{sample.sample_type} sample</p>
        </div>
        <a
          href={samplesApi.getQR(sample.sample_id)}
          target="_blank"
          className="btn btn-secondary flex items-center gap-2"
        >
          <QrCode className="h-5 w-5" />
          QR Code
        </a>
        <a
          href={samplesApi.getReport(sample.sample_id)}
          target="_blank"
          className="btn btn-primary flex items-center gap-2"
        >
          <FileText className="h-5 w-5" />
          PDF Report
        </a>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Sample Info */}
        <div className="lg:col-span-2 card">
          <h2 className="text-lg font-semibold mb-4">Sample Information</h2>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <p className="text-sm text-gray-500">Status</p>
              <p className="font-medium capitalize">{sample.status.replace('_', ' ')}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Patient ID</p>
              <p className="font-medium">{sample.patient_id || '-'}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Collection Date</p>
              <p className="font-medium">{new Date(sample.collection_date).toLocaleString()}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Expiry Date</p>
              <p className={`font-medium ${sample.is_expired ? 'text-red-600' : ''}`}>
                {sample.expiry_date ? new Date(sample.expiry_date).toLocaleDateString() : '-'}
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Storage Location</p>
              <p className="font-medium">{sample.storage_location || '-'}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Storage Conditions</p>
              <p className="font-medium">{sample.storage_conditions || '-'}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Container</p>
              <p className="font-medium">{sample.container_type || '-'}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Volume</p>
              <p className="font-medium">{sample.volume || '-'}</p>
            </div>
          </div>
          {sample.notes && (
            <div className="mt-4 pt-4 border-t">
              <p className="text-sm text-gray-500">Notes</p>
              <p className="mt-1">{sample.notes}</p>
            </div>
          )}
        </div>

        {/* QR Code */}
        <div className="card text-center">
          <h2 className="text-lg font-semibold mb-4">QR Code</h2>
          <img 
            src={samplesApi.getQR(sample.sample_id)} 
            alt="QR Code"
            className="mx-auto w-40 h-40"
          />
          <p className="text-sm text-gray-500 mt-2">Scan to view sample</p>
        </div>
      </div>

      {/* Chain of Custody */}
      <div className="card">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold">Chain of Custody</h2>
          <button 
            onClick={() => setShowEventForm(!showEventForm)}
            className="btn btn-primary flex items-center gap-2"
          >
            <Plus className="h-5 w-5" />
            Add Event
          </button>
        </div>

        {showEventForm && (
          <form 
            onSubmit={(e) => { e.preventDefault(); addEvent.mutate(eventData) }}
            className="mb-6 p-4 bg-gray-50 rounded-lg space-y-4"
          >
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="label">Event Type</label>
                <select
                  value={eventData.event_type}
                  onChange={(e) => setEventData({ ...eventData, event_type: e.target.value })}
                  className="input"
                >
                  {eventTypes.map(type => (
                    <option key={type} value={type}>{type}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="label">To Location</label>
                <input
                  type="text"
                  value={eventData.to_location}
                  onChange={(e) => setEventData({ ...eventData, to_location: e.target.value })}
                  className="input"
                  placeholder="e.g., Freezer A-1"
                />
              </div>
            </div>
            <div>
              <label className="label">Reason</label>
              <input
                type="text"
                value={eventData.reason}
                onChange={(e) => setEventData({ ...eventData, reason: e.target.value })}
                className="input"
                placeholder="Reason for transfer"
              />
            </div>
            <div className="flex gap-2">
              <button type="submit" className="btn btn-primary" disabled={addEvent.isPending}>
                {addEvent.isPending ? 'Saving...' : 'Save Event'}
              </button>
              <button type="button" onClick={() => setShowEventForm(false)} className="btn btn-secondary">
                Cancel
              </button>
            </div>
          </form>
        )}

        {/* Timeline */}
        <div className="space-y-4">
          {chain?.length ? chain.map((event: any, index: number) => (
            <div key={event.id} className="flex gap-4">
              <div className="flex flex-col items-center">
                <div className="w-10 h-10 rounded-full bg-primary-100 flex items-center justify-center">
                  {event.event_type === 'transferred' ? (
                    <MapPin className="h-5 w-5 text-primary-600" />
                  ) : (
                    <Clock className="h-5 w-5 text-primary-600" />
                  )}
                </div>
                {index < chain.length - 1 && <div className="w-0.5 h-full bg-gray-200 mt-2" />}
              </div>
              <div className="flex-1 pb-4">
                <p className="font-medium text-gray-900 capitalize">{event.event_type.replace('_', ' ')}</p>
                <p className="text-sm text-gray-500">
                  {new Date(event.timestamp).toLocaleString()}
                  {event.recorder_name && ` • by ${event.recorder_name}`}
                </p>
                {event.to_location && (
                  <p className="text-sm mt-1">
                    <span className="text-gray-500">Location:</span> {event.to_location}
                  </p>
                )}
                {event.reason && (
                  <p className="text-sm">
                    <span className="text-gray-500">Reason:</span> {event.reason}
                  </p>
                )}
              </div>
            </div>
          )) : (
            <p className="text-gray-500 text-center py-4">No events recorded yet</p>
          )}
        </div>
      </div>
    </div>
  )
}
