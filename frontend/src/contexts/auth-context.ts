import { createContext } from 'react'
import type { RegisterInput } from '../services/authService'
import type { User } from '../types'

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
