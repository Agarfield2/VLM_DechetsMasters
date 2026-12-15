import { api } from './api'
import type { Card, CollectionGain, ScanInfo, ScanResult } from '../types'

export const scanService = {
  /** Envoie la photo. Le consentement est transmis au serveur, qui refuse sans lui. */
  scan(file: File, token: string, signal?: AbortSignal) {
    const form = new FormData()
    form.append('consent', 'true')
    form.append('image', file)
    return api<ScanResult>('/scan', { method: 'POST', body: form, token, signal })
  },
  /** Correction manuelle : confirme la suggestion ou choisit une autre carte. */
  resolve: (scanId: number, slug: string, token: string) =>
    api<{ scan: ScanInfo; card: Card; collection: CollectionGain }>(`/scans/${scanId}/resolve`, { method: 'POST', body: { slug }, token }),
}
