import type { Card } from '../types'

export default function CardSheet({ card }: { card: Card }) {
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
