import { useState } from 'react'
import type { FormEvent } from 'react'
import { Link } from 'react-router-dom'
import Field from '../../components/Field'
import { useAuth } from '../../hooks/useAuth'
import { ApiError } from '../../services/api'
import { authService } from '../../services/authService'

export default function Profile() {
  const { user, token, logout } = useAuth()
  const [confirming, setConfirming] = useState(false)
  const [password, setPassword] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)
  if (!user || !token) return null

  async function deleteAccount(event: FormEvent) {
    event.preventDefault()
    setError(null)
    setBusy(true)
    try {
      await authService.deleteAccount(password, token as string)
      logout()
    } catch (caught) {
      setError(caught instanceof ApiError ? caught.message : 'Suppression impossible.')
      setBusy(false)
    }
  }

  return (
    <>
      <section className="panel">
        <h1>Mon profil</h1>
        <p><strong>{user.username}</strong></p>
        <p className="muted">{user.email}</p>
        <p><Link to="/collection">Voir ma collection</Link></p>
        <button className="btn btn--ghost" type="button" onClick={logout}>Se déconnecter</button>
      </section>

      <section className="panel panel--danger" aria-labelledby="danger-title">
        <h2 id="danger-title">Mes données</h2>
        <p>
          Tes photos ne sont jamais conservées. Tu peux supprimer ton compte, tes scans et ta collection.
          Plus d'informations : <Link to="/confidentialite">confidentialité</Link>.
        </p>
        {!confirming ? (
          <button type="button" className="btn btn--danger" onClick={() => setConfirming(true)}>
            Supprimer mon compte
          </button>
        ) : (
          <form onSubmit={deleteAccount} noValidate>
            <p role="alert"><strong>Cette action est définitive.</strong> Ton compte, tes scans et ta collection seront effacés.</p>
            <Field label="Confirme avec ton mot de passe" name="delete-password" type="password" autoComplete="current-password"
              value={password} onChange={(e) => setPassword(e.target.value)} />
            {error && <p className="form-error" role="alert">{error}</p>}
            <div className="scan-actions">
              <button type="submit" className="btn btn--danger" disabled={busy || password === ''}>
                {busy ? 'Suppression…' : 'Supprimer définitivement'}
              </button>
              <button type="button" className="btn btn--ghost" disabled={busy}
                onClick={() => { setConfirming(false); setPassword(''); setError(null) }}>
                Annuler
              </button>
            </div>
          </form>
        )}
      </section>
    </>
  )
}
