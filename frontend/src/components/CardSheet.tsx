import { Hourglass, Recycle, Trash2, TriangleAlert } from 'lucide-react'
import type { Card } from '../types'
import { CardIcon, FamilyIcon } from './icons'

export default function CardSheet({ card }: { card: Card }) {
  return (
    <article className={`sheet rarity-${card.rarity.code}`}>
      <header className="sheet__head">
        <div className="sheet__icon">
          <CardIcon slug={card.slug} familySlug={card.family.slug} size={52} />
        </div>
        <h1>{card.name}</h1>
        <div className="sheet__meta">
          <span className="badge">{card.rarity.label}</span>
          <span className="family-tag" style={{ borderColor: card.family.color }}>
            <FamilyIcon slug={card.family.slug} size={15} /> {card.family.name}
          </span>
        </div>
      </header>

      <p>{card.description}</p>

      <dl className="facts">
        <div className="fact">
          <dt><Hourglass className="inline-icon" size={18} aria-hidden="true" /> Temps de dégradation</dt>
          <dd>{card.degradation.label}</dd>
        </div>
        <div className="fact">
          <dt><TriangleAlert className="inline-icon" size={18} aria-hidden="true" /> Pollution</dt>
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
          <dt><Trash2 className="inline-icon" size={18} aria-hidden="true" /> Bonne poubelle</dt>
          <dd><span className={`bin bin--${card.bin.code}`}>{card.bin.label}</span></dd>
        </div>
        <div className="fact">
          <dt><Recycle className="inline-icon" size={18} aria-hidden="true" /> Comment bien le trier</dt>
          <dd>{card.recyclingTip}</dd>
        </div>
      </dl>
    </article>
  )
}
