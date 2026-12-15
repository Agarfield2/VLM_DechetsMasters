import { api } from './api'
import type { Card, Family, Rarity } from '../types'

export interface CardFilters {
  q?: string
  family?: string
  rarity?: string
  sort?: string
}

export const cardService = {
  list(filters: CardFilters, signal?: AbortSignal) {
    const params = new URLSearchParams()
    for (const [key, value] of Object.entries(filters)) {
      if (value) params.set(key, value)
    }
    const query = params.toString()
    return api<{ count: number; cards: Card[] }>(`/cards${query ? `?${query}` : ''}`, { signal })
  },
  get: (slug: string, signal?: AbortSignal) =>
    api<{ card: Card }>(`/cards/${encodeURIComponent(slug)}`, { signal }),
  meta: (signal?: AbortSignal) => api<{ families: Family[]; rarities: Rarity[] }>('/meta', { signal }),
}
