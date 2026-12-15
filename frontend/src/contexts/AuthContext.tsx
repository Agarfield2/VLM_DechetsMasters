import { createContext, useCallback, useEffect, useMemo, useRef, useState } from 'react'
import type { ReactNode } from 'react'
import { authService } from '../services/authService'
import type { RegisterInput } from '../services/authService'
import type { User } from '../types'

const TOKEN_KEY = 'dm_token'

export interface AuthContextValue {
  user: User | null
  token: string | null
  /** true tant qu'on verifie un jeton deja stocke (evite un flash « deconnecte »). */
  loading: boolean
  /** true apres une deconnexion volontaire : les routes protegees renvoient alors a l'accueil et non a /connexion. */
  signedOut: boolean
  login: (email: string, password: string) => Promise<void>
  register: (input: RegisterInput) => Promise<void>
  logout: () => void
}

export const AuthContext = createContext<AuthContextValue | null>(null)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(() => localStorage.getItem(TOKEN_KEY))
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState<boolean>(() => localStorage.getItem(TOKEN_KEY) !== null)

  // Jeton qu'on vient de recevoir du serveur (connexion / inscription) : pas besoin de le re-verifier.
  const freshToken = useRef<string | null>(null)

  const [signedOut, setSignedOut] = useState(false)

  const clearSession = useCallback(() => {
    freshToken.current = null
    localStorage.removeItem(TOKEN_KEY)
    setToken(null)
    setUser(null)
  }, [])

  const logout = useCallback(() => {
    clearSession()
    setSignedOut(true)
  }, [clearSession])

  useEffect(() => {
    if (!token || freshToken.current === token) {
      setLoading(false)
      return
    }
    let cancelled = false
    authService
      .me(token)
      .then(({ user }) => {
        if (!cancelled) setUser(user)
      })
      .catch(() => {
        // jeton expire ou compte supprime
        if (!cancelled) clearSession()
      })
      .finally(() => {
        if (!cancelled) setLoading(false)
      })
    return () => {
      cancelled = true
    }
  }, [token, clearSession])

  const accept = useCallback((result: { token: string; user: User }) => {
    freshToken.current = result.token
    setSignedOut(false)
    localStorage.setItem(TOKEN_KEY, result.token)
    setToken(result.token)
    setUser(result.user)
  }, [])

  const value = useMemo<AuthContextValue>(
    () => ({
      user,
      token,
      loading,
      signedOut,
      login: async (email, password) => accept(await authService.login(email, password)),
      register: async (input) => accept(await authService.register(input)),
      logout,
    }),
    [user, token, loading, signedOut, accept, logout],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}
