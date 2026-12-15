import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { ApiError } from '../../services/api'
import { cardService } from '../../services/cardService'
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

function CardSheet({ card }: { card: Card }) {
  return (
    <article className={`sheet rarity-${card.rarity.code}`}>
      <header className="sheet__head">
        <div className="sheet__icon" aria-hidden="true">{card.icon}</div>
        <h1>{card.name}</h1>
        <div className="sheet__meta">
          <span className="badge">{card.rarity.label}</span>
          <span className="family-tag" style={{ borderColor: card.family.color }}>
            {card.family.icon} {card.family.name}
          </span>
        </div>
      </header>

      <p>{card.description}</p>

      <dl className="facts">
        <div className="fact">
          <dt>⏳ Temps de dégradation</dt>
          <dd>{card.degradation.label}</dd>
        </div>
        <div className="fact">
          <dt>☠️ Pollution</dt>
          <dd>
            <span className="meter" role="img" aria-label={`Niveau de pollution ${card.pollution.level} sur 5`}>
              {[1, 2, 3, 4, 5].map((n) => (
                <span key={n} className={n <= card.pollution.level ? 'meter__dot meter__dot--on' : 'meter__dot'} />
              ))}
            </span>
            <span>{card.pollution.text}</span>
          </dd>
        </div>
        <div className="fact">
          <dt>🗑️ Bonne poubelle</dt>
          <dd><span className={`bin bin--${card.bin.code}`}>{card.bin.label}</span></dd>
        </div>
        <div className="fact">
          <dt>♻️ Comment bien le trier</dt>
          <dd>{card.recyclingTip}</dd>
        </div>
      </dl>
    </article>
  )
}
