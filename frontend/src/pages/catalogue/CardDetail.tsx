import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { ApiError } from '../../services/api'
import { cardService } from '../../services/cardService'
import CardSheet from '../../components/CardSheet'
import type { Card } from '../../types'

export default function CardDetail() {
  const { slug = '' } = useParams()
  const [result, setResult] = useState<{ slug: string; card: Card | null; error: { status: number; message: string } | null } | null>(null)
  const current = result?.slug === slug ? result : null
  const card = current?.card ?? null
  const error = current?.error ?? null

  useEffect(() => {
    const controller = new AbortController()
    cardService
      .get(slug, controller.signal)
      .then((res) => setResult({ slug, card: res.card, error: null }))
      .catch((caught: unknown) => {
        if (caught instanceof DOMException && caught.name === 'AbortError') return
        setResult({
          slug,
          card: null,
          error: caught instanceof ApiError
            ? { status: caught.status, message: caught.message }
            : { status: 0, message: 'Chargement impossible.' },
        })
      })
    return () => controller.abort()
  }, [slug])

  return (
    <>
      <p><Link to="/catalogue">← Retour au catalogue</Link></p>
      {error && (
        <div className="notice notice--error" role="alert">
          <h1>{error.status === 404 ? 'Carte introuvable' : 'Oups'}</h1>
          <p>{error.status === 404 ? "Cette carte n'existe pas dans le catalogue." : error.message}</p>
        </div>
      )}
      {!error && !card && <p role="status">Chargement…</p>}
      {card && <CardSheet card={card} />}
    </>
  )
}
