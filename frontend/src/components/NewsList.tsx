import type { NewsArticle } from '../types'

interface NewsListProps {
  articles: NewsArticle[]
}

export default function NewsList({ articles }: NewsListProps) {
  if (articles.length === 0) {
    return <p className="text-gray-400">Haber bulunamadı.</p>
  }

  return (
    <div className="space-y-4">
      {articles.map(article => (
        <a
          key={article.id}
          href={article.url}
          target="_blank"
          rel="noopener noreferrer"
          className="block bg-gray-800 rounded-lg p-4 hover:bg-gray-700 transition-colors"
        >
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm text-gray-400">{article.source}</span>
            <span className={`px-2 py-1 rounded text-xs font-medium ${
              article.sentiment === 'pozitif' ? 'bg-green-500/20 text-green-400' :
              article.sentiment === 'negatif' ? 'bg-red-500/20 text-red-400' :
              'bg-gray-600/20 text-gray-400'
            }`}>
              {article.sentiment === 'pozitif' ? '📈 Pozitif' :
               article.sentiment === 'negatif' ? '📉 Negatif' : '➡️ Nötr'}
            </span>
          </div>
          <h4 className="font-semibold text-white mb-1">{article.title}</h4>
          {article.summary && (
            <p className="text-sm text-gray-400 line-clamp-2">{article.summary}</p>
          )}
        </a>
      ))}
    </div>
  )
}
