import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { samplesApi } from '../services/api'
import { Plus, Search, ChevronLeft, ChevronRight } from 'lucide-react'

const statusColors: Record<string, string> = {
  collected: 'bg-blue-100 text-blue-800',
  received: 'bg-green-100 text-green-800',
  in_transit: 'bg-yellow-100 text-yellow-800',
  stored: 'bg-purple-100 text-purple-800',
  processing: 'bg-orange-100 text-orange-800',
  analyzed: 'bg-teal-100 text-teal-800',
  disposed: 'bg-gray-100 text-gray-800',
}

export default function SampleList() {
  const [page, setPage] = useState(1)
  const [search, setSearch] = useState('')

  const { data, isLoading } = useQuery({
    queryKey: ['samples', page, search],
    queryFn: () => samplesApi.list({ page, search }).then(r => r.data)
  })

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Samples</h1>
          <p className="text-gray-500">{data?.total || 0} samples total</p>
        </div>
        <Link to="/samples/new" className="btn btn-primary flex items-center gap-2">
          <Plus className="h-5 w-5" />
          New Sample
        </Link>
      </div>

      {/* Search */}
      <div className="relative">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-gray-400" />
        <input
          type="text"
          placeholder="Search samples..."
          value={search}
          onChange={(e) => { setSearch(e.target.value); setPage(1) }}
          className="input pl-10"
        />
      </div>

      {/* Table */}
      <div className="card overflow-hidden p-0">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50 border-b border-gray-200">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Sample ID</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Type</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Location</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Collection Date</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Events</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {isLoading ? (
                <tr>
                  <td colSpan={6} className="px-6 py-12 text-center text-gray-500">Loading...</td>
                </tr>
              ) : data?.items?.length ? (
                data.items.map((sample: any) => (
                  <tr key={sample.id} className="hover:bg-gray-50">
                    <td className="px-6 py-4">
                      <Link to={`/samples/${sample.sample_id}`} className="font-medium text-primary-600 hover:text-primary-700">
                        {sample.sample_id}
                      </Link>
                    </td>
                    <td className="px-6 py-4 text-gray-900 capitalize">{sample.sample_type}</td>
                    <td className="px-6 py-4">
                      <span className={`px-2 py-1 rounded-full text-xs font-medium ${statusColors[sample.status] || 'bg-gray-100'}`}>
                        {sample.status.replace('_', ' ')}
                      </span>
                    </td>
                    <td className="px-6 py-4 text-gray-600">{sample.current_location || '-'}</td>
                    <td className="px-6 py-4 text-gray-600">
                      {new Date(sample.collection_date).toLocaleDateString()}
                    </td>
                    <td className="px-6 py-4 text-gray-600">{sample.chain_event_count}</td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan={6} className="px-6 py-12 text-center text-gray-500">No samples found</td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        {/* Pagination */}
        {data && data.pages > 1 && (
          <div className="flex items-center justify-between px-6 py-3 border-t border-gray-200">
            <p className="text-sm text-gray-600">
              Page {page} of {data.pages}
            </p>
            <div className="flex gap-2">
              <button
                onClick={() => setPage(p => Math.max(1, p - 1))}
                disabled={page === 1}
                className="btn btn-secondary p-2 disabled:opacity-50"
              >
                <ChevronLeft className="h-5 w-5" />
              </button>
              <button
                onClick={() => setPage(p => Math.min(data.pages, p + 1))}
                disabled={page === data.pages}
                className="btn btn-secondary p-2 disabled:opacity-50"
              >
                <ChevronRight className="h-5 w-5" />
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
