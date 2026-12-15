import { api } from './api'
import type { User } from '../types'

export interface AuthResult {
  token: string
  user: User
}

export interface RegisterInput {
  email: string
  username: string
  password: string
  consent: boolean
}

export const authService = {
  register: (input: RegisterInput) => api<AuthResult>('/auth/register', { method: 'POST', body: input }),
  login: (email: string, password: string) =>
    api<AuthResult>('/auth/login', { method: 'POST', body: { email, password } }),
  deleteAccount: (password: string, token: string) =>
    api<{ deleted: boolean }>('/auth/me', { method: 'DELETE', body: { password }, token }),
  me: (token: string) => api<{ user: User }>('/auth/me', { token }),
}
