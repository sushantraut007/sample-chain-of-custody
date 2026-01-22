import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { reportsApi } from '../services/api'
import { 
  TestTube2, 
  Clock, 
  AlertTriangle, 
  Activity,
  Plus,
  ArrowRight
} from 'lucide-react'

export default function Dashboard() {
  const { data: stats, isLoading } = useQuery({
    queryKey: ['statistics'],
    queryFn: () => reportsApi.getStatistics().then(r => r.data)
  })

  const { data: expiring } = useQuery({
    queryKey: ['expiring'],
    queryFn: () => reportsApi.getExpiring(7).then(r => r.data)
  })

  const statCards = [
    {
      name: 'Total Samples',
      value: stats?.total_samples || 0,
      icon: TestTube2,
      color: 'bg-blue-500',
    },
    {
      name: 'Recent Events (24h)',
      value: stats?.recent_events_24h || 0,
      icon: Activity,
      color: 'bg-green-500',
    },
    {
      name: 'Expiring Soon',
      value: expiring?.count || 0,
      icon: Clock,
      color: 'bg-yellow-500',
    },
    {
      name: 'Expired',
      value: stats?.expired_samples || 0,
      icon: AlertTriangle,
      color: 'bg-red-500',
    },
  ]

  if (isLoading) {
    return <div className="flex items-center justify-center h-64">Loading...</div>
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-500">Sample Chain of Custody Overview</p>
        </div>
        <Link to="/samples/new" className="btn btn-primary flex items-center gap-2">
          <Plus className="h-5 w-5" />
          New Sample
        </Link>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {statCards.map((stat) => (
          <div key={stat.name} className="card">
            <div className="flex items-center gap-4">
              <div className={`${stat.color} p-3 rounded-lg`}>
                <stat.icon className="h-6 w-6 text-white" />
              </div>
              <div>
                <p className="text-sm text-gray-500">{stat.name}</p>
                <p className="text-2xl font-bold text-gray-900">{stat.value}</p>
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Status Breakdown */}
        <div className="card">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Samples by Status</h2>
          <div className="space-y-3">
            {stats?.by_status && Object.entries(stats.by_status).map(([status, count]) => (
              <div key={status} className="flex items-center justify-between">
                <span className="text-gray-600 capitalize">{status.replace('_', ' ')}</span>
                <div className="flex items-center gap-3">
                  <div className="w-32 h-2 bg-gray-200 rounded-full overflow-hidden">
                    <div 
                      className="h-full bg-primary-500 rounded-full"
                      style={{ width: `${((count as number) / (stats.total_samples || 1)) * 100}%` }}
                    />
                  </div>
                  <span className="text-gray-900 font-medium w-8 text-right">{count as number}</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Expiring Samples */}
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-gray-900">Expiring Soon</h2>
            <Link to="/samples?status=expiring" className="text-primary-600 hover:text-primary-700 text-sm flex items-center gap-1">
              View all <ArrowRight className="h-4 w-4" />
            </Link>
          </div>
          {expiring?.samples?.length ? (
            <div className="space-y-3">
              {expiring.samples.slice(0, 5).map((sample: any) => (
                <Link 
                  key={sample.id}
                  to={`/samples/${sample.sample_id}`}
                  className="flex items-center justify-between p-3 bg-gray-50 rounded-lg hover:bg-gray-100"
                >
                  <div>
                    <p className="font-medium text-gray-900">{sample.sample_id}</p>
                    <p className="text-sm text-gray-500">{sample.sample_type}</p>
                  </div>
                  <div className="text-right">
                    <p className={`font-medium ${sample.days_until_expiry <= 0 ? 'text-red-600' : sample.days_until_expiry <= 3 ? 'text-yellow-600' : 'text-gray-900'}`}>
                      {sample.days_until_expiry <= 0 ? 'Expired' : `${sample.days_until_expiry} days`}
                    </p>
                  </div>
                </Link>
              ))}
            </div>
          ) : (
            <p className="text-gray-500 text-center py-8">No samples expiring soon</p>
          )}
        </div>
      </div>
    </div>
  )
}
