import { useState } from 'react'
import type { ChangeEvent, FormEvent } from 'react'

type Detection = {
  label: string
  confidence: number
  box: {
    xmin: number
    ymin: number
    xmax: number
    ymax: number
  }
}

type DetectionResult = {
  detected: boolean
  status: 'confirmation_required' | 'low_confidence' | 'no_detection'
  needs_confirmation: boolean
  confirmation_threshold: number
  categories: string[]
  top_detection: Detection | null
  detections: Detection[]
}

export default function Scan() {
  const [file, setFile] = useState<File | null>(null)
  const [previewUrl, setPreviewUrl] = useState<string | null>(null)
  const [result, setResult] = useState<DetectionResult | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  const [confirmedDetection, setConfirmedDetection] = useState<string | null>(null)

  const handleFileChange = (event: ChangeEvent<HTMLInputElement>) => {
    const selected = event.target.files?.[0] ?? null
    setFile(selected)
    setResult(null)
    setError(null)
    setConfirmedDetection(null)

    if (previewUrl) {
      URL.revokeObjectURL(previewUrl)
    }
    setPreviewUrl(selected ? URL.createObjectURL(selected) : null)
  }

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    if (!file) {
      setError('Selectionnez une photographie.')
      return
    }

    setLoading(true)
    setError(null)
    setResult(null)

    const formData = new FormData()
    formData.append('image', file)

    try {
      const response = await fetch('/api/scan', {
        method: 'POST',
        body: formData,
      })
      const body = await response.json()
      if (!response.ok) {
        throw new Error(body.error ?? 'Analyse impossible.')
      }
      setResult(body)
    } catch (caughtError) {
      setError(caughtError instanceof Error ? caughtError.message : 'Analyse impossible.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main>
      <h1>Scanner un dechet</h1>
      <form onSubmit={handleSubmit}>
        <input
          type="file"
          accept="image/jpeg,image/png,image/webp"
          onChange={handleFileChange}
        />
        {previewUrl && (
          <img
            src={previewUrl}
            alt="Apercu du dechet"
            style={{ maxWidth: '100%', maxHeight: 320, display: 'block', margin: '1rem 0' }}
          />
        )}
        <button type="submit" disabled={!file || loading}>
          {loading ? 'Analyse...' : 'Analyser'}
        </button>
      </form>

      {error && <p role="alert">{error}</p>}

      {result && (
        <section aria-live="polite">
          <h2>Resultat</h2>
          {result.top_detection ? (
            <>
              <p>
                <strong>{result.top_detection.label}</strong>
                {' - '}
                {Math.round(result.top_detection.confidence * 100)} %
              </p>
              {result.status === 'confirmation_required' && (
                <div>
                  <p>Confirmez-vous cette identification avant toute attribution de récompense ?</p>
                  <button
                    type="button"
                    onClick={() => setConfirmedDetection(result.top_detection?.label ?? null)}
                  >
                    Confirmer
                  </button>
                  <button type="button" onClick={() => setConfirmedDetection(null)}>
                    Ce n'est pas ça
                  </button>
                </div>
              )}
              {result.status === 'low_confidence' && (
                <p>Confiance insuffisante. Une confirmation humaine est nécessaire.</p>
              )}
              {confirmedDetection && (
                <p role="status">Déchet confirmé : {confirmedDetection}</p>
              )}
              <ul>
                {result.detections.map((detection, index) => (
                  <li key={`${detection.label}-${index}`}>
                    {detection.label} : {Math.round(detection.confidence * 100)} %
                  </li>
                ))}
              </ul>
            </>
          ) : (
            <p>Aucun dechet identifiable n'a ete detecte. Essayez une photo plus nette.</p>
          )}
        </section>
      )}
    </main>
  )
}