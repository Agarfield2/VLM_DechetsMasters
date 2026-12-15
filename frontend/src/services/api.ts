const BASE_URL: string = import.meta.env.VITE_API_URL ?? '/api'

export class ApiError extends Error {
  readonly status: number
  readonly fields: Record<string, string>

  constructor(status: number, message: string, fields: Record<string, string> = {}) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.fields = fields
  }
}

interface Options {
  method?: 'GET' | 'POST' | 'DELETE'
  body?: unknown
  token?: string | null
  signal?: AbortSignal
}

/** Appel JSON vers l'API PHP. Leve ApiError (message lisible + erreurs par champ) si le statut n'est pas 2xx. */
export async function api<T>(path: string, { method = 'GET', body, token, signal }: Options = {}): Promise<T> {
  const headers: Record<string, string> = { Accept: 'application/json' }
  const isForm = body instanceof FormData
  // Pour un FormData, le navigateur fixe lui-meme le Content-Type (avec la frontiere multipart)
  if (body !== undefined && !isForm) headers['Content-Type'] = 'application/json'
  if (token) headers.Authorization = `Bearer ${token}`

  let response: Response
  try {
    response = await fetch(`${BASE_URL}${path}`, {
      method,
      headers,
      body: body === undefined ? undefined : isForm ? body : JSON.stringify(body),
      signal,
    })
  } catch (error) {
    if (error instanceof DOMException && error.name === 'AbortError') throw error
    throw new ApiError(0, 'Impossible de joindre le serveur. Vérifie ta connexion.')
  }

  let data: unknown = null
  try {
    data = await response.json()
  } catch {
    // corps vide ou non JSON : on s'appuie sur le statut
  }
  if (!response.ok) {
    const payload = (data ?? {}) as { error?: string; fields?: Record<string, string> }
    throw new ApiError(response.status, payload.error ?? 'Une erreur est survenue.', payload.fields)
  }
  return data as T
}
