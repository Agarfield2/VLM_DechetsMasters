import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'

/** Reserve un groupe de routes aux joueurs connectes ; revient sur la page demandee apres connexion. */
export default function ProtectedRoute() {
  const { user, loading, signedOut } = useAuth()
  const location = useLocation()

  if (loading) return <p role="status">Chargement…</p>
  if (!user && signedOut) return <Navigate to="/" replace />
  if (!user) return <Navigate to="/connexion" replace state={{ from: location.pathname }} />
  return <Outlet />
}
