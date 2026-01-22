import { Outlet, Link, useLocation } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import { 
  LayoutDashboard, 
  TestTube2, 
  QrCode, 
  LogOut,
  Menu,
  X
} from 'lucide-react'
import { useState } from 'react'

const navigation = [
  { name: 'Dashboard', href: '/', icon: LayoutDashboard },
  { name: 'Samples', href: '/samples', icon: TestTube2 },
  { name: 'QR Scanner', href: '/scanner', icon: QrCode },
]

export default function Layout() {
  const { user, logout } = useAuth()
  const location = useLocation()
  const [sidebarOpen, setSidebarOpen] = useState(false)

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Mobile sidebar */}
      <div className={`fixed inset-0 z-50 lg:hidden ${sidebarOpen ? '' : 'hidden'}`}>
        <div className="fixed inset-0 bg-gray-900/80" onClick={() => setSidebarOpen(false)} />
        <div className="fixed inset-y-0 left-0 w-64 bg-primary-900">
          <div className="flex items-center justify-between px-6 py-4">
            <span className="text-xl font-bold text-white">CoC Tracker</span>
            <button onClick={() => setSidebarOpen(false)} className="text-white">
              <X className="h-6 w-6" />
            </button>
          </div>
          <nav className="mt-6 px-3">
            {navigation.map((item) => (
              <Link
                key={item.name}
                to={item.href}
                onClick={() => setSidebarOpen(false)}
                className={`flex items-center gap-3 px-3 py-2 rounded-lg mb-1 ${
                  location.pathname === item.href
                    ? 'bg-primary-800 text-white'
                    : 'text-primary-100 hover:bg-primary-800'
                }`}
              >
                <item.icon className="h-5 w-5" />
                {item.name}
              </Link>
            ))}
          </nav>
        </div>
      </div>

      {/* Desktop sidebar */}
      <div className="hidden lg:fixed lg:inset-y-0 lg:flex lg:w-64 lg:flex-col">
        <div className="flex flex-col flex-grow bg-primary-900 overflow-y-auto">
          <div className="flex items-center px-6 py-4 border-b border-primary-800">
            <TestTube2 className="h-8 w-8 text-white" />
            <span className="ml-3 text-xl font-bold text-white">CoC Tracker</span>
          </div>
          <nav className="mt-6 flex-1 px-3">
            {navigation.map((item) => (
              <Link
                key={item.name}
                to={item.href}
                className={`flex items-center gap-3 px-3 py-2 rounded-lg mb-1 ${
                  location.pathname === item.href
                    ? 'bg-primary-800 text-white'
                    : 'text-primary-100 hover:bg-primary-800'
                }`}
              >
                <item.icon className="h-5 w-5" />
                {item.name}
              </Link>
            ))}
          </nav>
          <div className="p-4 border-t border-primary-800">
            <div className="flex items-center gap-3 text-white">
              <div className="h-8 w-8 rounded-full bg-primary-700 flex items-center justify-center">
                {user?.username?.charAt(0).toUpperCase()}
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium truncate">{user?.full_name || user?.username}</p>
                <p className="text-xs text-primary-300 truncate">{user?.role}</p>
              </div>
              <button onClick={logout} className="p-2 hover:bg-primary-800 rounded-lg">
                <LogOut className="h-5 w-5" />
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Main content */}
      <div className="lg:pl-64">
        <div className="sticky top-0 z-40 flex items-center gap-4 bg-white border-b border-gray-200 px-4 py-3 lg:hidden">
          <button onClick={() => setSidebarOpen(true)} className="text-gray-600">
            <Menu className="h-6 w-6" />
          </button>
          <span className="font-semibold text-gray-900">Chain of Custody</span>
        </div>
        <main className="p-6">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
