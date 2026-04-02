import type { Portfolio, PortfolioSuggestion } from '../types'

interface PortfolioViewProps {
  portfolio: Portfolio
  suggestions: PortfolioSuggestion[]
}

export default function PortfolioView({ portfolio, suggestions }: PortfolioViewProps) {
  const plColor = portfolio.total_profit_loss >= 0 ? 'text-green-400' : 'text-red-400'

  return (
    <div className="space-y-6">
      {/* Summary */}
      <div className="bg-gray-800 rounded-lg p-6">
        <h2 className="text-xl font-bold mb-4">Portföy Özeti</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div>
            <div className="text-gray-400 text-sm">Toplam Değer</div>
            <div className="text-2xl font-bold">${portfolio.total_value.toFixed(2)}</div>
          </div>
          <div>
            <div className="text-gray-400 text-sm">Maliyet</div>
            <div className="text-2xl font-bold">${portfolio.total_cost.toFixed(2)}</div>
          </div>
          <div>
            <div className="text-gray-400 text-sm">Kar/Zarar</div>
            <div className={`text-2xl font-bold ${plColor}`}>
              {portfolio.total_profit_loss >= 0 ? '+' : ''}{portfolio.total_profit_loss.toFixed(2)}
            </div>
          </div>
          <div>
            <div className="text-gray-400 text-sm">Kar/Zarar %</div>
            <div className={`text-2xl font-bold ${plColor}`}>
              {portfolio.total_profit_loss_percent >= 0 ? '+' : ''}{portfolio.total_profit_loss_percent.toFixed(2)}%
            </div>
          </div>
        </div>
      </div>

      {/* Holdings */}
      <div className="bg-gray-800 rounded-lg p-6">
        <h3 className="text-lg font-bold mb-4">Hisselerim</h3>
        {portfolio.holdings.length === 0 ? (
          <p className="text-gray-400">Henüz hisse eklenmemiş.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="text-left text-gray-400 border-b border-gray-700">
                  <th className="pb-2">Sembol</th>
                  <th className="pb-2">Adet</th>
                  <th className="pb-2">Alış Fiyatı</th>
                  <th className="pb-2">Güncel Fiyat</th>
                  <th className="pb-2">Kar/Zarar</th>
                  <th className="pb-2">%</th>
                </tr>
              </thead>
              <tbody>
                {portfolio.holdings.map(h => (
                  <tr key={h.id} className="border-b border-gray-700/50">
                    <td className="py-3 font-semibold">{h.symbol}</td>
                    <td className="py-3">{h.quantity}</td>
                    <td className="py-3">${h.avg_price.toFixed(2)}</td>
                    <td className="py-3">${h.current_price?.toFixed(2)}</td>
                    <td className={`py-3 ${(h.profit_loss || 0) >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                      {((h.profit_loss || 0) >= 0 ? '+' : '')}{h.profit_loss?.toFixed(2)}
                    </td>
                    <td className={`py-3 ${(h.profit_loss_percent || 0) >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                      {((h.profit_loss_percent || 0) >= 0 ? '+' : '')}{h.profit_loss_percent?.toFixed(2)}%
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Suggestions */}
      {suggestions.length > 0 && (
        <div className="bg-gray-800 rounded-lg p-6">
          <h3 className="text-lg font-bold mb-4">Öneriler</h3>
          <div className="space-y-3">
            {suggestions.map((s, i) => (
              <div key={i} className={`p-4 rounded-lg border ${
                s.action === 'sat' ? 'bg-red-500/20 border-red-500' :
                s.action === 'ekle' ? 'bg-green-500/20 border-green-500' :
                'bg-gray-700 border-gray-600'
              }`}>
                <div className="flex items-center justify-between">
                  <span className="font-bold">{s.symbol}</span>
                  <span className={`px-2 py-1 rounded text-sm font-medium ${
                    s.action === 'sat' ? 'bg-red-500 text-white' :
                    s.action === 'ekle' ? 'bg-green-500 text-white' :
                    'bg-gray-600 text-white'
                  }`}>
                    {s.action === 'sat' ? 'SAT' : s.action === 'ekle' ? 'EKLE' : 'TUT'}
                  </span>
                </div>
                <p className="text-sm mt-2 text-gray-300">{s.reason}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
