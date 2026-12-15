async function req(path, opts = {}) {
  const res = await fetch(`/api${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...opts,
  })
  if (!res.ok) {
    let msg = res.statusText
    try {
      const body = await res.json()
      msg = Array.isArray(body.detail) ? body.detail.map((d) => d.msg).join('; ') : body.detail || body.error?.message || msg
    } catch {}
    throw new Error(msg)
  }
  return res.status === 204 ? null : res.json()
}

export const api = {
  watchlist: (sentiment) => req(`/watchlist?include_sentiment=${sentiment}`),
  addStock: (body) => req('/watchlist', { method: 'POST', body: JSON.stringify(body) }),
  removeStock: (symbol) => req(`/watchlist/${symbol}`, { method: 'DELETE' }),
  candles: (symbol, range) => req(`/market/candles/${symbol}?range=${range}`),
  addAlert: (body) => req('/alerts', { method: 'POST', body: JSON.stringify(body) }),
  deleteAlert: (id) => req(`/alerts/${id}`, { method: 'DELETE' }),
  dismissAlert: (id) => req(`/alerts/${id}/dismiss`, { method: 'PATCH' }),
}
