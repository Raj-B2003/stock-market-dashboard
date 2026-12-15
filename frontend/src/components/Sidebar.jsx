import { useState } from 'react'

const money = (n) => (n >= 0 ? '+' : '-') + Math.abs(n).toFixed(2)

function StockCard({ item, active, sentimentOn, onSelect, onRemove }) {
  const variant = sentimentOn && item.sentiment ? item.sentiment.border_variant : ''
  const up = item.change_pct >= 0
  return (
    <li>
      <div className={`card ${active ? 'active' : ''} ${variant}`}>
        <button className="card-main" onClick={() => onSelect(item.symbol)}>
          <span className="sym">{item.symbol}</span>
          <span className="price">{item.price.toFixed(2)}</span>
          <span className={`chg ${up ? 'up' : 'down'}`}>{up ? '+' : ''}{item.change_pct}%</span>
        </button>
        {item.pnl !== null && (
          <p className={`pnl ${item.pnl >= 0 ? 'up' : 'down'}`}>
            P&amp;L {money(item.pnl)} ({item.pnl_pct}%)
          </p>
        )}
        {sentimentOn && item.sentiment && (
          <details className="why">
            <summary>{item.sentiment.label} ({item.sentiment.score})</summary>
            <ul>{item.sentiment.headlines.map((h) => <li key={h.text}>{h.text}</li>)}</ul>
          </details>
        )}
        {item.alerts.some((a) => a.status === 'ACTIVE') && (
          <p className="tag">{item.alerts.filter((a) => a.status === 'ACTIVE').length} alert(s) set</p>
        )}
        <button className="x" aria-label={`Remove ${item.symbol}`} onClick={() => onRemove(item.symbol)}>×</button>
      </div>
    </li>
  )
}

export default function Sidebar({ items, summary, selected, sentiment, onSelect, onToggleSentiment, onAdd, onRemove }) {
  const [form, setForm] = useState({ symbol: '', entry_price: '', quantity: '' })
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value })

  const submit = async (e) => {
    e.preventDefault()
    const body = { symbol: form.symbol }
    if (form.entry_price) body.entry_price = Number(form.entry_price)
    if (form.quantity) body.quantity = Number(form.quantity)
    await onAdd(body)
    setForm({ symbol: '', entry_price: '', quantity: '' })
  }

  return (
    <aside className="sidebar">
      <h2>Watchlist</h2>
      <label className="switch">
        <input type="checkbox" checked={sentiment} onChange={onToggleSentiment} />
        <span>Sentiment analysis</span>
      </label>
      {sentiment && <p className="legend"><i className="dot bullish" />Bullish <i className="dot bearish" />Bearish <i className="dot neutral" />Neutral</p>}
      <ul className="cards">
        {items.map((i) => (
          <StockCard key={i.symbol} item={i} active={i.symbol === selected} sentimentOn={sentiment} onSelect={onSelect} onRemove={onRemove} />
        ))}
        {items.length === 0 && <li className="empty">Your watchlist is empty. Add a ticker below.</li>}
      </ul>
      {summary && summary.invested > 0 && (
        <p className={`summary ${summary.total_pnl >= 0 ? 'up' : 'down'}`}>
          Portfolio {money(summary.total_pnl)} ({summary.total_pnl_pct}%)
        </p>
      )}
      <form className="add" onSubmit={submit}>
        <input required placeholder="Ticker, e.g. AAPL" value={form.symbol} onChange={set('symbol')} aria-label="Ticker" />
        <input type="number" step="any" min="0" placeholder="Entry price (optional)" value={form.entry_price} onChange={set('entry_price')} aria-label="Entry price" />
        <input type="number" step="any" min="0" placeholder="Quantity (optional)" value={form.quantity} onChange={set('quantity')} aria-label="Quantity" />
        <button type="submit">Add to watchlist</button>
      </form>
    </aside>
  )
}
