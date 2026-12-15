import { useAuth } from '../../hooks/useAuth'

export default function Profile() {
  const { user, logout } = useAuth()
  if (!user) return null

  return (
    <section className="panel">
      <h1>Mon profil</h1>
      <p><strong>{user.username}</strong></p>
      <p className="muted">{user.email}</p>
      <button
        className="btn btn--ghost"
        type="button"
        onClick={logout}
      >
        Se déconnecter
      </button>
    </section>
  )
}
