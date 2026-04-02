import { Link, useLocation } from 'react-router-dom'

const navItems = [
  { path: '/', label: 'Ana Sayfa' },
  { path: '/exchanges', label: 'Borsalar' },
  { path: '/portfolio', label: 'Portföyüm' },
  { path: '/alerts', label: 'Alarmlar' },
]

export default function Navigation() {
  const location = useLocation()

  return (
    <nav className="bg-gray-800 border-b border-gray-700">
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          <Link to="/" className="text-xl font-bold text-green-500">
            📈 Hisse Tahmin
          </Link>
          <div className="flex space-x-4">
            {navItems.map(item => (
              <Link
                key={item.path}
                to={item.path}
                className={`px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                  location.pathname === item.path
                    ? 'bg-gray-700 text-white'
                    : 'text-gray-300 hover:bg-gray-700'
                }`}
              >
                {item.label}
              </Link>
            ))}
          </div>
        </div>
      </div>
    </nav>
  )
}
