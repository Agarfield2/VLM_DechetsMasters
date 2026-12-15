import { api } from './api'
import type { Collection } from '../types'

export const collectionService = {
  get: (token: string, signal?: AbortSignal) => api<Collection>('/collection', { token, signal }),
}
