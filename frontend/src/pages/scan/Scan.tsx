import { Camera, ImagePlus } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import CardPicker from '../../components/CardPicker'
import CardSheet from '../../components/CardSheet'
import CollectionNotice from '../../components/CollectionNotice'
import { useAuth } from '../../hooks/useAuth'
import { ApiError } from '../../services/api'
import { scanService } from '../../services/scanService'
import type { Card, CollectionGain, ScanResult } from '../../types'

const MAX_BYTES = 10 * 1024 * 1024
const ACCEPTED = ['image/jpeg', 'image/png', 'image/webp']

/** Etape du parcours : la photo est choisie, analysee, puis la carte est retenue (par l'IA ou par le joueur). */
type Step =
  | { name: 'capture' }
  | { name: 'analysing' }
  | { name: 'result'; result: ScanResult }
  | { name: 'picking'; result: ScanResult }
  | { name: 'done'; card: Card; gain: CollectionGain }

export default function Scan() {
  const { token } = useAuth()
  const [consent, setConsent] = useState(false)
  const [file, setFile] = useState<File | null>(null)
  const [previewUrl, setPreviewUrl] = useState<string | null>(null)
  const [step, setStep] = useState<Step>({ name: 'capture' })
  const [error, setError] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)
  const cameraRef = useRef<HTMLInputElement>(null)
  const fileRef = useRef<HTMLInputElement>(null)

  // Libere l'aperçu : la photo ne reste pas en memoire une fois le scan termine
  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl)
    }
  }, [previewUrl])

  function discardPhoto() {
    setFile(null)
    setPreviewUrl(null)
    if (cameraRef.current) cameraRef.current.value = ''
    if (fileRef.current) fileRef.current.value = ''
  }

  function restart() {
    discardPhoto()
    setError(null)
    setStep({ name: 'capture' })
  }

  function choose(selected: File | undefined) {
    setError(null)
    if (!selected) return
    if (!ACCEPTED.includes(selected.type)) {
      setError('Format non accepté : choisis une photo JPEG, PNG ou WebP.')
      return
    }
    if (selected.size > MAX_BYTES) {
      setError('La photo est trop lourde (10 Mo maximum).')
      return
    }
    setFile(selected)
    setPreviewUrl(URL.createObjectURL(selected))
  }

  async function analyse() {
    if (!file || !token) return
    setError(null)
    setStep({ name: 'analysing' })
    try {
      const result = await scanService.scan(file, token)
      discardPhoto() // l'analyse est faite : on oublie la photo
      setStep(
        result.scan.status === 'identified' && result.card
          ? { name: 'result', result }
          : result.scan.status === 'uncertain'
            ? { name: 'result', result }
            : { name: 'picking', result },
      )
    } catch (caught) {
      setError(caught instanceof ApiError ? caught.message : "L'analyse a échoué. Réessaie.")
      setStep({ name: 'capture' })
    }
  }

  async function resolve(result: ScanResult, card: Card) {
    if (!token) return
    setBusy(true)
    setError(null)
    try {
      const resolved = await scanService.resolve(result.scan.id, card.slug, token)
      setStep({ name: 'done', card: resolved.card, gain: resolved.collection })
    } catch (caught) {
      setError(caught instanceof ApiError ? caught.message : 'Impossible d\'enregistrer ton choix.')
    } finally {
      setBusy(false)
    }
  }

  const percent = (value: number) => `${Math.round(value * 100)} %`

  return (
    <>
      <h1>Scanner un déchet</h1>

      {error && <p className="form-error" role="alert">{error}</p>}

      {(step.name === 'capture' || step.name === 'analysing') && (
        <section className="panel panel--wide" aria-labelledby="capture-title">
          <h2 id="capture-title">1. Prends ton déchet en photo</h2>
          <div className="field field--check">
            <input id="scan-consent" type="checkbox" checked={consent} onChange={(e) => setConsent(e.target.checked)} />
            <label htmlFor="scan-consent">
              J'accepte que ma photo soit envoyée pour être analysée par l'IA. Elle n'est pas conservée : seule la
              carte trouvée est enregistrée. <Link to="/confidentialite">En savoir plus</Link>
            </label>
          </div>

          <div className="scan-actions">
            <button type="button" className="btn" disabled={!consent || step.name === 'analysing'}
              onClick={() => cameraRef.current?.click()}>
              <Camera size={20} aria-hidden="true" /> Prendre une photo
            </button>
            <button type="button" className="btn btn--ghost" disabled={!consent || step.name === 'analysing'}
              onClick={() => fileRef.current?.click()}>
              <ImagePlus size={20} aria-hidden="true" /> Choisir un fichier
            </button>
          </div>
          <input ref={cameraRef} className="visually-hidden" type="file" accept="image/*" capture="environment"
            aria-label="Prendre une photo" onChange={(e) => choose(e.target.files?.[0])} tabIndex={-1} />
          <input ref={fileRef} className="visually-hidden" type="file" accept={ACCEPTED.join(',')}
            aria-label="Choisir un fichier image" onChange={(e) => choose(e.target.files?.[0])} tabIndex={-1} />
          {!consent && <p className="field__hint">Coche la case pour activer l'appareil photo.</p>}

          {previewUrl && (
            <figure className="preview">
              <img src={previewUrl} alt="Aperçu de ta photo" />
            </figure>
          )}

          <button type="button" className="btn btn--accent" disabled={!file || !consent || step.name === 'analysing'}
            onClick={analyse}>
            {step.name === 'analysing' ? 'Analyse en cours…' : 'Analyser'}
          </button>
          {step.name === 'analysing' && <p role="status">L'IA regarde ta photo…</p>}
        </section>
      )}

      {step.name === 'result' && step.result.scan.status === 'identified' && step.result.card && (
        <section aria-labelledby="result-title">
          <h2 id="result-title">Déchet identifié ({percent(step.result.scan.confidence)})</h2>
          <CollectionNotice gain={step.result.collection} />
          <CardSheet card={step.result.card} />
          <div className="scan-actions">
            <button type="button" className="btn btn--ghost" onClick={() => setStep({ name: 'picking', result: step.result })}>
              Ce n'est pas la bonne carte
            </button>
            <button type="button" className="btn" onClick={restart}>Scanner un autre déchet</button>
          </div>
        </section>
      )}

      {step.name === 'result' && step.result.scan.status === 'uncertain' && step.result.suggestion && (
        <section aria-labelledby="uncertain-title">
          <h2 id="uncertain-title">Je ne suis pas sûr ({percent(step.result.scan.confidence)})</h2>
          <p>Est-ce bien cette carte ?</p>
          <div className="scan-actions">
            <button type="button" className="btn" disabled={busy}
              onClick={() => resolve(step.result, step.result.suggestion as Card)}>
              Oui, c'est cette carte
            </button>
            <button type="button" className="btn btn--ghost" disabled={busy}
              onClick={() => setStep({ name: 'picking', result: step.result })}>
              Non, je choisis moi-même
            </button>
          </div>
          <CardSheet card={step.result.suggestion} />
        </section>
      )}

      {step.name === 'picking' && (
        <section aria-labelledby="pick-title">
          <h2 id="pick-title">
            {step.result.scan.status === 'unknown' ? "Je n'ai pas reconnu ce déchet" : 'Choisis la bonne carte'}
          </h2>
          {step.result.warning && <p className="notice notice--error">{step.result.warning}</p>}
          <CardPicker disabled={busy} onPick={(card) => resolve(step.result, card)} />
          <p><button type="button" className="btn btn--ghost" onClick={restart}>Annuler</button></p>
        </section>
      )}

      {step.name === 'done' && (
        <section aria-labelledby="done-title">
          <h2 id="done-title">Carte retenue</h2>
          <CollectionNotice gain={step.gain} />
          <CardSheet card={step.card} />
          <div className="scan-actions">
            <button type="button" className="btn" onClick={restart}>Scanner un autre déchet</button>
          </div>
        </section>
      )}
    </>
  )
}
