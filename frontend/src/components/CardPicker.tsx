import { useEffect, useState } from 'react'
import { cardService } from '../services/cardService'
import type { Card } from '../types'
import { CardIcon } from './icons'

const plain = (text: string) => text.normalize('NFD').replace(/\p{Diacritic}/gu, '').toLowerCase()

interface Props {
  onPick: (card: Card) => void
  disabled?: boolean
}

/** Liste de toutes les cartes avec recherche : sert a la correction manuelle quand l'IA doute ou se trompe. */
export default function CardPicker({ onPick, disabled }: Props) {
  const [cards, setCards] = useState<Card[] | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [search, setSearch] = useState('')

  useEffect(() => {
    const controller = new AbortController()
    cardService
      .list({ sort: 'name' }, controller.signal)
      .then((res) => setCards(res.cards))
      .catch((caught: unknown) => {
        if (caught instanceof DOMException && caught.name === 'AbortError') return
        setError(caught instanceof Error ? caught.message : 'Chargement impossible.')
      })
    return () => controller.abort()
  }, [])

  const shown = (cards ?? []).filter((c) => plain(c.name).includes(plain(search.trim())))

  return (
    <div className="picker">
      <div className="field">
        <label htmlFor="picker-search">Chercher ton déchet dans la liste</label>
        <input id="picker-search" type="search" value={search} onChange={(e) => setSearch(e.target.value)}
          placeholder="bouteille, pile, mégot…" />
      </div>
      {error && <p className="form-error" role="alert">{error}</p>}
      {!error && !cards && <p role="status">Chargement des cartes…</p>}
      {cards && shown.length === 0 && <p>Aucune carte ne correspond.</p>}
      <ul className="picker__list">
        {shown.map((card) => (
          <li key={card.slug}>
            <button type="button" className={`picker__item rarity-${card.rarity.code}`} disabled={disabled}
              onClick={() => onPick(card)}>
              <CardIcon slug={card.slug} familySlug={card.family.slug} size={18} />
              <span>{card.name}</span>
              <span className="badge">{card.rarity.label}</span>
            </button>
          </li>
        ))}
      </ul>
    </div>
  )
}
