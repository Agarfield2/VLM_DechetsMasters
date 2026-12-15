import { useEffect, useState } from 'react'
import { Camera, Lock } from 'lucide-react'
import { Link } from 'react-router-dom'
import CardTile from '../../components/CardTile'
import { FamilyIcon } from '../../components/icons'
import { useAuth } from '../../hooks/useAuth'
import { collectionService } from '../../services/collectionService'
import type { Collection as CollectionData, OwnedCard } from '../../types'

type Show = 'all' | 'owned' | 'missing'

const SHOWS: { value: Show; label: string }[] = [
  { value: 'all', label: 'Toutes' },
  { value: 'owned', label: 'Possédées' },
  { value: 'missing', label: 'À découvrir' },
]

export default function Collection() {
  const { token } = useAuth()
  const [state, setState] = useState<{ data: CollectionData | null; error: string | null }>({ data: null, error: null })
  const [reload, setReload] = useState(0)
  const [show, setShow] = useState<Show>('all')
  const [family, setFamily] = useState('')

  useEffect(() => {
    if (!token) return
    const controller = new AbortController()
    collectionService
      .get(token, controller.signal)
      .then((data) => setState({ data, error: null }))
      .catch((caught: unknown) => {
        if (caught instanceof DOMException && caught.name === 'AbortError') return
        setState({ data: null, error: caught instanceof Error ? caught.message : 'Chargement impossible.' })
      })
    return () => controller.abort()
  }, [token, reload])

  const { data, error } = state
  if (error) {
    return (
      <div className="notice notice--error" role="alert">
        <p>{error}</p>
        <button type="button" className="btn btn--ghost" onClick={() => { setState({ data: null, error: null }); setReload((n) => n + 1) }}>
          Réessayer
        </button>
      </div>
    )
  }
  if (!data) return <p role="status">Chargement de ta collection…</p>

  const { progress } = data
  // Les cartes possedees d'abord (le tri est stable : l'ordre alphabetique est conserve dans chaque groupe)
  const cards = data.cards
    .filter((c) => (show === 'all' || (show === 'owned' ? c.quantity > 0 : c.quantity === 0)) && (!family || c.family.slug === family))
    .sort((a, b) => Number(b.quantity > 0) - Number(a.quantity > 0))

  return (
    <>
      <h1>Ma collection</h1>

      <section className="progress-card" aria-label="Progression">
        <p className="progress-card__figure">
          <strong>{progress.owned}</strong> / {progress.total} cartes
          <span className="muted"> ({progress.percent} %)</span>
        </p>
        <div className="bar" role="progressbar" aria-label="Progression de la collection" aria-valuemin={0}
          aria-valuemax={progress.total} aria-valuenow={progress.owned}>
          <div className="bar__fill" style={{ width: `${progress.percent}%` }} />
        </div>
        {progress.duplicates > 0 && (
          <p className="muted">{progress.duplicates} doublon{progress.duplicates > 1 ? 's' : ''} au total</p>
        )}
      </section>

      {progress.owned === 0 && (
        <div className="placeholder">
          <p>Ta collection est vide pour l'instant. Scanne ton premier déchet pour débloquer une carte !</p>
          <Link to="/scan" className="btn"><Camera size={20} aria-hidden="true" /> Scanner un déchet</Link>
        </div>
      )}

      <h2>Par famille</h2>
      <ul className="family-progress">
        {data.families.map((f) => (
          <li key={f.slug}>
            <span><FamilyIcon slug={f.slug} /> {f.name}</span>
            <strong>{f.owned}/{f.total}</strong>
          </li>
        ))}
      </ul>

      <h2>Par rareté</h2>
      <ul className="family-progress">
        {data.rarities.map((r) => (
          <li key={r.code} className={`rarity-${r.code}`}>
            <span className="badge">{r.label}</span>
            <strong>{r.owned}/{r.total}</strong>
          </li>
        ))}
      </ul>

      <h2>Mes cartes</h2>
      <div className="filters__row">
        <div role="group" aria-label="Afficher" className="chips">
          {SHOWS.map((s) => (
            <button key={s.value} type="button" className="chip" aria-pressed={show === s.value} onClick={() => setShow(s.value)}>
              {s.label}
            </button>
          ))}
        </div>
        <div className="field">
          <label htmlFor="collection-family">Famille</label>
          <select id="collection-family" className="select" value={family} onChange={(e) => setFamily(e.target.value)}>
            <option value="">Toutes les familles</option>
            {data.families.map((f) => (
              <option key={f.slug} value={f.slug}>{f.name}</option>
            ))}
          </select>
        </div>
      </div>

      {cards.length === 0 ? (
        <p>Aucune carte dans cette sélection.</p>
      ) : (
        <ul className="card-grid card-grid--list">
          {cards.map((card) => (
            <li key={card.slug}>
              <OwnedTile card={card} />
            </li>
          ))}
        </ul>
      )}
    </>
  )
}

function OwnedTile({ card }: { card: OwnedCard }) {
  if (card.quantity === 0) {
    return (
      <article className={`card-tile card-tile--locked rarity-${card.rarity.code}`} aria-label="Carte à découvrir">
        <div className="card-tile__icon" aria-hidden="true">
          <span className="card-icon card-icon--locked" style={{ width: 72, height: 72 }}><Lock size={32} strokeWidth={1.75} /></span>
        </div>
        <h3 className="card-tile__name">Carte à découvrir</h3>
        <span className="card-tile__family">{card.family.name}</span>
        <span className="badge">{card.rarity.label}</span>
      </article>
    )
  }
  return (
    <div className="owned">
      <CardTile card={card} to={`/cartes/${card.slug}`} />
      {card.quantity > 1 && <span className="owned__count" aria-label={`${card.quantity} exemplaires`}>×{card.quantity}</span>}
    </div>
  )
}
