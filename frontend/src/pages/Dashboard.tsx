import { useState } from 'react'
import { Link } from 'react-router-dom'
import { usePortfolio } from '../hooks/usePortfolio'

export default function Dashboard() {
  const [symbol, setSymbol] = useState('')
  const [exchange, setExchange] = useState('')
  const { portfolio, suggestions } = usePortfolio()

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault()
    if (symbol.trim()) {
      window.location.href = `/stock/${symbol}${exchange ? `?exchange=${exchange}` : ''}`
    }
  }

  return (
    <div className="space-y-8">
      {/* Search */}
      <div className="bg-gray-800 rounded-lg p-6">
        <h1 className="text-2xl font-bold mb-4">Hisse Ara</h1>
        <form onSubmit={handleSearch} className="flex gap-4">
          <input
            type="text"
            value={symbol}
            onChange={e => setSymbol(e.target.value.toUpperCase())}
            placeholder="Sembol (örn: AAPL, THYAO)"
            className="flex-1 bg-gray-700 rounded-lg px-4 py-3 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-green-500"
          />
          <input
            type="text"
            value={exchange}
            onChange={e => setExchange(e.target.value.toUpperCase())}
            placeholder="Borsa (opsiyonel)"
            className="w-40 bg-gray-700 rounded-lg px-4 py-3 text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-green-500"
          />
          <button
            type="submit"
            className="bg-green-500 hover:bg-green-600 text-white px-6 py-3 rounded-lg font-semibold transition-colors"
          >
            Ara
          </button>
        </form>
      </div>

      {/* Quick Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <Link to="/exchanges" className="bg-gray-800 rounded-lg p-6 hover:bg-gray-700 transition-colors">
          <div className="text-4xl mb-2">🌍</div>
          <h3 className="text-xl font-bold">18 Borsa</h3>
          <p className="text-gray-400">Tüm dünya borsaları</p>
        </Link>
        <Link to="/portfolio" className="bg-gray-800 rounded-lg p-6 hover:bg-gray-700 transition-colors">
          <div className="text-4xl mb-2">💼</div>
          <h3 className="text-xl font-bold">Portföyüm</h3>
          <p className="text-gray-400">
            {portfolio ? `$${portfolio.total_value.toFixed(2)}` : 'Henüz boş'}
          </p>
        </Link>
        <Link to="/alerts" className="bg-gray-800 rounded-lg p-6 hover:bg-gray-700 transition-colors">
          <div className="text-4xl mb-2">🔔</div>
          <h3 className="text-xl font-bold">Alarmlar</h3>
          <p className="text-gray-400">Fiyat alarmları oluştur</p>
        </Link>
      </div>

      {/* Suggestions */}
      {suggestions.length > 0 && (
        <div className="bg-gray-800 rounded-lg p-6">
          <h2 className="text-xl font-bold mb-4">Portföy Önerileri</h2>
          <div className="space-y-3">
            {suggestions.slice(0, 3).map((s, i) => (
              <Link
                key={i}
                to={`/stock/${s.symbol}`}
                className={`block p-4 rounded-lg border ${
                  s.action === 'sat' ? 'bg-red-500/20 border-red-500' :
                  s.action === 'ekle' ? 'bg-green-500/20 border-green-500' :
                  'bg-gray-700 border-gray-600'
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="font-bold text-lg">{s.symbol}</span>
                  <span className={`px-3 py-1 rounded font-medium ${
                    s.action === 'sat' ? 'bg-red-500 text-white' :
                    s.action === 'ekle' ? 'bg-green-500 text-white' :
                    'bg-gray-600 text-white'
                  }`}>
                    {s.action === 'sat' ? 'SAT' : s.action === 'ekle' ? 'EKLE' : 'TUT'}
                  </span>
                </div>
                <p className="text-sm mt-2 text-gray-300">{s.reason}</p>
              </Link>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
