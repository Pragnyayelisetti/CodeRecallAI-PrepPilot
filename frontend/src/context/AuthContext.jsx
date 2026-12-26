import {
  createContext,
  useContext,
  useState,
  useEffect,
  useCallback,
} from 'react'
import api, { authApi } from '../services/api'

const AuthContext = createContext(null)
export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)
  const expire = useCallback(() => setUser(null), [])
  useEffect(() => {
    let active = true
    sessionStorage.removeItem('cp_rag_token')
    const interceptor = api.interceptors.response.use(undefined, (err) => {
      if (
        err.response?.status === 401 &&
        err.response?.data?.detail === 'Sign in again to continue.'
      )
        expire()
      return Promise.reject(err)
    })
    authApi
      .getMe()
      .then((data) => {
        if (active) setUser(data)
      })
      .catch(() => {
        if (active) expire()
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
      api.interceptors.response.eject(interceptor)
    }
  }, [expire])
  // Other open tabs must never continue to show a previous user's dashboard.
  useEffect(() => {
    const change = (e) => {
      if (e.key === 'cr_account_changed') location.reload()
    }
    window.addEventListener('storage', change)
    return () => window.removeEventListener('storage', change)
  }, [])
  function update(next) {
    setUser(next)
    try {
      localStorage.setItem('cr_account_changed', String(Date.now()))
    } catch {
      /* private browsing */
    }
  }
  const logout = async () => {
    await authApi.logout()
    history.replaceState(null, '', location.pathname)
    update(null)
  }
  return (
    <AuthContext.Provider
      value={{ user, loading, login: update, logout, expire }}
    >
      {children}
    </AuthContext.Provider>
  )
}
export const useAuth = () => useContext(AuthContext)
