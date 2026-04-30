/**
 * In dev, default is '' so requests go to the Vite dev server and are proxied
 * to the backend (see `BACKEND_URL` in frontend/.env and vite.config.ts).
 * Set `VITE_API_URL` to override (e.g. production or a remote API).
 */
export const API_BASE = (() => {
  const explicit = import.meta.env.VITE_API_URL?.replace(/\/$/, '')
  if (explicit) return explicit
  if (import.meta.env.DEV) return ''
  return 'http://127.0.0.1:8000'
})()
