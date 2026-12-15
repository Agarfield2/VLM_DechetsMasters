import { useEffect, useState } from 'react'
import CardTile from '../../components/CardTile'
import { cardService } from '../../services/cardService'
import type { Card, Family, Rarity } from '../../types'

const SORTS = [
  { value: 'name', label: 'Nom (A à Z)' },
  { value: 'rarity', label: 'Rareté : des communes aux légendaires' },
  { value: 'rarity_desc', label: 'Rareté : des légendaires aux communes' },
  { value: 'degradation', label: 'Temps de dégradation' },
  { value: 'pollution', label: 'Pollution' },
]

export default function Catalogue() {
  const [families, setFamilies] = useState<Family[]>([])
  const [rarities, setRarities] = useState<Rarity[]>([])
  const [result, setResult] = useState<{ key: string; cards: Card[]; error: string | null } | null>(null)
  const [search, setSearch] = useState('')
  const [q, setQ] = useState('')
  const [family, setFamily] = useState('')
  const [rarity, setRarity] = useState('')
  const [sort, setSort] = useState('name')
  const [reload, setReload] = useState(0)

  // Familles et raretes : une seule fois
  useEffect(() => {
    const controller = new AbortController()
    cardService
      .meta(controller.signal)
      .then((meta) => {
        setFamilies(meta.families)
        setRarities(meta.rarities)
      })
      .catch(() => {
        // les filtres restent vides : le catalogue reste utilisable
      })
    return () => controller.abort()
  }, [])

  // Recherche : on attend la fin de la saisie pour ne pas appeler l'API a chaque lettre
  useEffect(() => {
    const timer = setTimeout(() => setQ(search.trim()), 250)
    return () => clearTimeout(timer)
  }, [search])

  // Le chargement est deduit : tant que le resultat recu ne correspond pas aux filtres courants, on charge.
  const requestKey = JSON.stringify([q, family, rarity, sort, reload])
  const loading = result?.key !== requestKey
  const cards = loading ? [] : (result?.cards ?? [])
  const error = loading ? null : (result?.error ?? null)

  useEffect(() => {
    const controller = new AbortController()
    cardService
      .list({ q, family, rarity, sort }, controller.signal)
      .then((res) => setResult({ key: requestKey, cards: res.cards, error: null }))
      .catch((caught: unknown) => {
        if (caught instanceof DOMException && caught.name === 'AbortError') return
        setResult({ key: requestKey, cards: [], error: caught instanceof Error ? caught.message : 'Chargement impossible.' })
      })
    return () => controller.abort()
  }, [q, family, rarity, sort, requestKey])

  const filtering = q !== '' || family !== '' || rarity !== ''

  return (
    <>
      <h1>Catalogue</h1>
      <p className="muted">Toutes les cartes à débloquer. Plus une carte est rare, plus elle est difficile à croiser.</p>

      <div className="filters">
        <div className="field">
          <label htmlFor="search">Rechercher une carte</label>
          <input id="search" type="search" value={search} onChange={(e) => setSearch(e.target.value)}
            placeholder="bouteille, pile, mégot…" />
        </div>
        <div className="filters__row">
          <div className="field">
            <label htmlFor="family">Famille</label>
            <select id="family" className="select" value={family} onChange={(e) => setFamily(e.target.value)}>
              <option value="">Toutes les familles</option>
              {families.map((f) => (
                <option key={f.slug} value={f.slug}>{f.icon} {f.name}</option>
              ))}
            </select>
          </div>
          <div className="field">
            <label htmlFor="sort">Trier par</label>
            <select id="sort" className="select" value={sort} onChange={(e) => setSort(e.target.value)}>
              {SORTS.map((s) => (
                <option key={s.value} value={s.value}>{s.label}</option>
              ))}
            </select>
          </div>
        </div>
        <div role="group" aria-label="Filtrer par rareté" className="chips">
          <button type="button" className="chip" aria-pressed={rarity === ''} onClick={() => setRarity('')}>
            Toutes
          </button>
          {rarities.map((r) => (
            <button key={r.code} type="button" className={`chip rarity-${r.code}`} aria-pressed={rarity === r.code}
              onClick={() => setRarity(rarity === r.code ? '' : r.code)}>
              {r.label}
              {r.cardCount !== undefined && <span className="chip__count"> ({r.cardCount})</span>}
            </button>
          ))}
        </div>
      </div>

      <div aria-live="polite">
        {error && (
          <div className="notice notice--error" role="alert">
            <p>{error}</p>
            <button type="button" className="btn btn--ghost" onClick={() => setReload((n) => n + 1)}>Réessayer</button>
          </div>
        )}
        {!error && loading && <p role="status">Chargement des cartes…</p>}
        {!error && !loading && cards.length === 0 && (
          <div className="placeholder">
            <p>Aucune carte ne correspond à ta recherche.</p>
            {filtering && (
              <button type="button" className="btn btn--ghost" onClick={() => { setSearch(''); setFamily(''); setRarity('') }}>
                Effacer les filtres
              </button>
            )}
          </div>
        )}
        {!error && !loading && cards.length > 0 && (
          <>
            <p className="muted">{cards.length} carte{cards.length > 1 ? 's' : ''}</p>
            <div className="card-grid">
              {cards.map((card) => (
                <CardTile key={card.slug} card={card} to={`/cartes/${card.slug}`} />
              ))}
            </div>
          </>
        )}
      </div>

      {rarities.length > 0 && (
        <section aria-labelledby="legend-title" className="legend">
          <h2 id="legend-title">Les niveaux de rareté</h2>
          <ul>
            {rarities.map((r) => (
              <li key={r.code} className={`rarity-${r.code}`}>
                <span className="badge">{r.label}</span>
                <span>{r.cardCount} carte{(r.cardCount ?? 0) > 1 ? 's' : ''}, environ {r.sharePct} % des apparitions</span>
              </li>
            ))}
          </ul>
        </section>
      )}
    </>
  )
}
