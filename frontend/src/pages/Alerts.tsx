import { useState } from 'react'
import { useAlerts } from '../hooks/useAlerts'

export default function Alerts() {
  const { alerts, loading, createAlert, deleteAlert } = useAlerts()
  const [symbol, setSymbol] = useState('')
  const [condition, setCondition] = useState('price_above')
  const [targetValue, setTargetValue] = useState('')

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault()
    if (symbol && targetValue) {
      await createAlert({
        symbol: symbol.toUpperCase(),
        condition,
        target_value: parseFloat(targetValue)
      })
      setSymbol('')
      setTargetValue('')
    }
  }

  if (loading) {
    return <div className="text-center py-20 text-gray-400">Yükleniyor...</div>
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Fiyat Alarmları</h1>

      {/* Create Alert */}
      <div className="bg-gray-800 rounded-lg p-6">
        <h3 className="text-lg font-bold mb-4">Yeni Alarm Oluştur</h3>
        <form onSubmit={handleCreate} className="flex gap-4 items-end">
          <div className="flex-1">
            <label className="block text-sm text-gray-400 mb-2">Hisse Sembolü</label>
            <input
              type="text"
              value={symbol}
              onChange={e => setSymbol(e.target.value.toUpperCase())}
              placeholder="örn: AAPL"
              className="w-full bg-gray-700 rounded-lg px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-green-500"
            />
          </div>
          <div className="flex-1">
            <label className="block text-sm text-gray-400 mb-2">Koşul</label>
            <select
              value={condition}
              onChange={e => setCondition(e.target.value)}
              className="w-full bg-gray-700 rounded-lg px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-green-500"
            >
              <option value="price_above">Fiyat üstünde</option>
              <option value="price_below">Fiyat altında</option>
            </select>
          </div>
          <div className="flex-1">
            <label className="block text-sm text-gray-400 mb-2">Hedef Fiyat</label>
            <input
              type="number"
              step="any"
              value={targetValue}
              onChange={e => setTargetValue(e.target.value)}
              placeholder="150.00"
              className="w-full bg-gray-700 rounded-lg px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-green-500"
            />
          </div>
          <button
            type="submit"
            className="bg-green-500 hover:bg-green-600 text-white px-6 py-3 rounded-lg font-semibold"
          >
            Alarm Kur
          </button>
        </form>
      </div>

      {/* Alert List */}
      <div className="bg-gray-800 rounded-lg p-6">
        <h3 className="text-lg font-bold mb-4">Aktif Alarmlar</h3>
        {alerts.length === 0 ? (
          <p className="text-gray-400">Henüz alarm oluşturulmamış.</p>
        ) : (
          <div className="space-y-3">
            {alerts.map(alert => (
              <div key={alert.id} className="flex items-center justify-between bg-gray-700 rounded-lg p-4">
                <div>
                  <span className="font-bold text-lg">{alert.symbol}</span>
                  <span className="text-gray-400 ml-2">
                    {alert.condition === 'price_above' ? '>' : '<'} ${alert.target_value}
                  </span>
                </div>
                <button
                  onClick={() => deleteAlert(alert.id)}
                  className="text-red-400 hover:text-red-300 font-medium"
                >
                  Sil
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
