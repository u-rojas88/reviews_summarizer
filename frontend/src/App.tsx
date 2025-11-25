import { useEffect, useMemo, useState } from 'react'
import { analyzeUrl, getHistory, getProduct, type AnalyzeResponse, type HistoryItem, type ProductSummary } from './api'

export default function App() {
  const [url, setUrl] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<AnalyzeResponse | null>(null)
  const [history, setHistory] = useState<HistoryItem[]>([])
  const [selected, setSelected] = useState<ProductSummary | null>(null)

  useEffect(() => {
    getHistory().then(setHistory).catch(() => {})
  }, [])

  const sentimentLabel = useMemo(() => {
    if (!result?.sentiment_score && result?.sentiment_score !== 0) return ''
    const s = result.sentiment_score
    if (s > 0.2) return 'Positive'
    if (s < -0.2) return 'Negative'
    return 'Mixed'
  }, [result])

  async function onAnalyze() {
    setLoading(true)
    setError(null)
    setResult(null)
    try {
      const r = await analyzeUrl(url)
      setResult(r)
      const hist = await getHistory()
      setHistory(hist)
    } catch (e: any) {
      setError(e?.message ?? 'Error')
    } finally {
      setLoading(false)
    }
  }

  async function onSelect(pid: number) {
    try {
      const p = await getProduct(pid)
      setSelected(p)
    } catch {
      /* ignore */
    }
  }

  return (
    <div style={{ maxWidth: 960, margin: '0 auto', padding: 24, fontFamily: 'system-ui, -apple-system, Segoe UI, Roboto, Ubuntu, Cantarell, Noto Sans, sans-serif' }}>
      <h1>Amazon Reviews Summarizer</h1>

      <div style={{ display: 'flex', gap: 8 }}>
        <input
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          placeholder="Paste Amazon product reviews URL"
          style={{ flex: 1, padding: 8 }}
        />
        <button disabled={loading || !url} onClick={onAnalyze} style={{ padding: '8px 12px' }}>
          {loading ? 'Analyzing…' : 'Analyze'}
        </button>
      </div>
      {error && <div style={{ color: 'crimson', marginTop: 8 }}>{error}</div>}

      {result && (
        <div style={{ marginTop: 16, padding: 16, border: '1px solid #ddd', borderRadius: 8 }}>
          <h2>Summary</h2>
          <div><strong>Sentiment:</strong> {sentimentLabel} ({result.sentiment_score.toFixed(2)})</div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16, marginTop: 8 }}>
            <div>
              <h3>Pros</h3>
              <pre style={{ whiteSpace: 'pre-wrap' }}>{result.pros}</pre>
            </div>
            <div>
              <h3>Cons</h3>
              <pre style={{ whiteSpace: 'pre-wrap' }}>{result.cons}</pre>
            </div>
          </div>
          <h3 style={{ marginTop: 8 }}>Overall</h3>
          <p style={{ whiteSpace: 'pre-wrap' }}>{result.summary}</p>
        </div>
      )}

      <div style={{ marginTop: 24 }}>
        <h2>History</h2>
        <ul>
          {history.map((h) => (
            <li key={h.product_id}>
              <button onClick={() => onSelect(h.product_id)} style={{ marginRight: 8 }}>View</button>
              <code>{h.url}</code>
            </li>
          ))}
        </ul>
        {selected && (
          <div style={{ marginTop: 16, padding: 16, border: '1px solid #ddd', borderRadius: 8 }}>
            <h3>Saved Summary</h3>
            <div><strong>URL:</strong> <code>{selected.url}</code></div>
            {selected.summary ? (
              <>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16, marginTop: 8 }}>
                  <div>
                    <h4>Pros</h4>
                    <pre style={{ whiteSpace: 'pre-wrap' }}>{selected.pros}</pre>
                  </div>
                  <div>
                    <h4>Cons</h4>
                    <pre style={{ whiteSpace: 'pre-wrap' }}>{selected.cons}</pre>
                  </div>
                </div>
                <h4 style={{ marginTop: 8 }}>Overall</h4>
                <p style={{ whiteSpace: 'pre-wrap' }}>{selected.summary}</p>
                <div><strong>Sentiment:</strong> {selected.sentiment_score?.toFixed(2)}</div>
              </>
            ) : (
              <p>No summary stored for this product yet.</p>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
