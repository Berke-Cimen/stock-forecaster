import { useState, useEffect } from 'react'
import { stockApi } from '../services/api'
import type { Exchange } from '../types'

export default function Exchanges() {
  const [exchanges, setExchanges] = useState<Exchange[]>([])

  useEffect(() => {
    stockApi.getExchanges().then(data => setExchanges(data))
  }, [])

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Desteklenen Borsalar</h1>
      <p className="text-gray-400">Sistem şu anda {exchanges.length} borsayı desteklemektedir.</p>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {exchanges.map(ex => (
          <div key={ex.code} className="bg-gray-800 rounded-lg p-4">
            <div className="flex items-center justify-between mb-2">
              <span className="text-xl font-bold">{ex.code}</span>
              <span className="px-2 py-1 bg-gray-700 rounded text-sm">{ex.region}</span>
            </div>
            <p className="text-gray-400 text-sm">{ex.name}</p>
          </div>
        ))}
      </div>
    </div>
  )
}
