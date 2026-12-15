import { Sparkles } from 'lucide-react'
import { Link } from 'react-router-dom'
import type { CollectionGain } from '../types'

/** Message apres un scan : nouvelle carte, ou doublon avec le nombre d'exemplaires. */
export default function CollectionNotice({ gain }: { gain: CollectionGain | null }) {
  if (!gain) return null
  return (
    <p className={gain.isNew ? 'notice notice--success' : 'notice'} role="status">
      {gain.isNew ? (
        <>
          <Sparkles className="inline-icon" size={18} aria-hidden="true" /> Nouvelle carte ajoutée à ta collection !
        </>
      ) : (
        `Doublon : tu possèdes maintenant cette carte en ${gain.quantity} exemplaires.`
      )}{' '}
      <Link to="/collection">Voir ma collection</Link>
    </p>
  )
}
