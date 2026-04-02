import { useState } from 'react'
import { usePortfolio } from '../hooks/usePortfolio'
import PortfolioView from '../components/PortfolioView'

export default function Portfolio() {
  const { portfolio, suggestions, loading, addHolding } = usePortfolio()
  const [showAddForm, setShowAddForm] = useState(false)

  if (loading) {
    return <div className="text-center py-20 text-gray-400">Yükleniyor...</div>
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Portföyüm</h1>
        <button
          onClick={() => setShowAddForm(!showAddForm)}
          className="bg-green-500 hover:bg-green-600 text-white px-4 py-2 rounded-lg font-semibold"
        >
          + Hisse Ekle
        </button>
      </div>

      {showAddForm && (
        <div className="bg-gray-800 rounded-lg p-6">
          <h3 className="text-lg font-bold mb-4">Yeni Hisse Ekle</h3>
          <form
            onSubmit={async (e) => {
              e.preventDefault()
              const form = e.target as HTMLFormElement
              await addHolding({
                symbol: (form.elements.namedItem('symbol') as HTMLInputElement).value.toUpperCase(),
                exchange: (form.elements.namedItem('exchange') as HTMLInputElement).value.toUpperCase(),
                quantity: parseFloat((form.elements.namedItem('quantity') as HTMLInputElement).value),
                avg_price: parseFloat((form.elements.namedItem('avgPrice') as HTMLInputElement).value)
              })
              setShowAddForm(false)
            }}
            className="grid grid-cols-2 md:grid-cols-5 gap-4"
          >
            <input name="symbol" type="text" placeholder="Sembol" required
              className="bg-gray-700 rounded-lg px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-green-500" />
            <input name="exchange" type="text" placeholder="Borsa" required
              className="bg-gray-700 rounded-lg px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-green-500" />
            <input name="quantity" type="number" step="any" placeholder="Adet" required
              className="bg-gray-700 rounded-lg px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-green-500" />
            <input name="avgPrice" type="number" step="any" placeholder="Alış Fiyatı" required
              className="bg-gray-700 rounded-lg px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-green-500" />
            <button type="submit"
              className="bg-green-500 hover:bg-green-600 text-white rounded-lg font-semibold">
              Kaydet
            </button>
          </form>
        </div>
      )}

      {portfolio && <PortfolioView portfolio={portfolio} suggestions={suggestions} />}
    </div>
  )
}
