import { createContext, useContext } from 'react'
import api from '../services/api'
export const Prep = createContext(null)
export const usePrep = () => useContext(Prep)
export const get = async (path) => (await api.get('/api/prep/' + path)).data
export const post = async (path, data = {}) =>
  (await api.post('/api/prep/' + path, data)).data
export const remove = async (path) =>
  (await api.delete('/api/prep/' + path)).data
export function message(e) {
  const detail = e.response?.data?.detail
  return Array.isArray(detail)
    ? detail.map((x) => x.msg).join(' · ')
    : detail ||
        'Could not reach the server. Check your connection and the backend.'
}
export const stamp = (s, opts = { month: 'short', day: 'numeric' }) =>
  s
    ? new Date(s + 'T12:00:00').toLocaleDateString('en-US', opts)
    : 'Date needed'
export function Title({ kicker, title, desc, children }) {
  return (
    <div className="title">
      <div>
        <div className="eyebrow">{kicker}</div>
        <h1>{title}</h1>
        {desc && <p>{desc}</p>}
      </div>
      <div className="row">{children}</div>
    </div>
  )
}
export function Icon({ icon: Glyph, tone = '' }) {
  return (
    <span className={'glyph ' + tone}>
      <Glyph size={20} />
    </span>
  )
}
