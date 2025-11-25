export type AnalyzeResponse = {
  product_id: number
  pros: string
  cons: string
  summary: string
  sentiment_score: number
}

export async function analyzeUrl(url: string, maxReviews = 20): Promise<AnalyzeResponse> {
  const resp = await fetch('/api/analyze', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ url, max_reviews: maxReviews }),
  })
  if (!resp.ok) throw new Error(await resp.text())
  return resp.json()
}

export type ProductSummary = {
  product_id: number
  url: string
  title?: string
  pros?: string
  cons?: string
  summary?: string
  sentiment_score?: number
}

export async function getProduct(productId: number): Promise<ProductSummary> {
  const resp = await fetch(`/api/products/${productId}`)
  if (!resp.ok) throw new Error(await resp.text())
  return resp.json()
}

export type HistoryItem = {
  product_id: number
  url: string
}

export async function getHistory(): Promise<HistoryItem[]> {
  const resp = await fetch('/api/history')
  if (!resp.ok) throw new Error(await resp.text())
  return resp.json()
}
