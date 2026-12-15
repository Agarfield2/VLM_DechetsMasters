import { useState } from 'react'
import type { FormEvent } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import Field from '../../components/Field'
import { useAuth } from '../../hooks/useAuth'
import { ApiError } from '../../services/api'

export default function Register() {
  const { user, register } = useAuth()
  const navigate = useNavigate()
  const [form, setForm] = useState({ email: '', username: '', password: '' })
  const [consent, setConsent] = useState(false)
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [globalError, setGlobalError] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)

  if (user) return <Navigate to="/catalogue" replace />

  const set = (key: keyof typeof form) => (e: React.ChangeEvent<HTMLInputElement>) =>
    setForm((f) => ({ ...f, [key]: e.target.value }))

  async function submit(event: FormEvent) {
    event.preventDefault()
    setErrors({})
    setGlobalError(null)
    if (!consent) {
      setErrors({ consent: 'Le consentement est obligatoire pour créer un compte' })
      return
    }
    setBusy(true)
    try {
      await register({ ...form, consent })
      navigate('/catalogue', { replace: true })
    } catch (caught) {
      if (caught instanceof ApiError) {
        setErrors(caught.fields)
        if (Object.keys(caught.fields).length === 0) setGlobalError(caught.message)
      } else {
        setGlobalError('Inscription impossible.')
      }
    } finally {
      setBusy(false)
    }
  }

  return (
    <section className="panel">
      <h1>Créer un compte</h1>
      <form onSubmit={submit} noValidate>
        <Field label="Email" name="email" type="email" autoComplete="email" required value={form.email}
          onChange={set('email')} error={errors.email} />
        <Field label="Pseudo" name="username" autoComplete="username" required value={form.username}
          onChange={set('username')} error={errors.username}
          hint="3 à 30 caractères : lettres, chiffres, _ ou -" />
        <Field label="Mot de passe" name="password" type="password" autoComplete="new-password" required
          value={form.password} onChange={set('password')} error={errors.password}
          hint="8 caractères minimum" />
        <div className="field field--check">
          <input id="consent" type="checkbox" checked={consent} onChange={(e) => setConsent(e.target.checked)}
            aria-describedby={errors.consent ? 'consent-error' : undefined} />
          <label htmlFor="consent">
            J'accepte que mon email et mon pseudo soient utilisés pour gérer mon compte. Mes photos ne sont
            pas conservées après l'analyse. <Link to="/confidentialite">Confidentialité</Link>
          </label>
        </div>
        {errors.consent && <p id="consent-error" className="field__error" role="alert">{errors.consent}</p>}
        {globalError && <p className="form-error" role="alert">{globalError}</p>}
        <button className="btn" type="submit" disabled={busy}>{busy ? 'Création…' : 'Créer mon compte'}</button>
      </form>
      <p className="panel__alt">Déjà inscrit ? <Link to="/connexion">Se connecter</Link></p>
    </section>
  )
}
