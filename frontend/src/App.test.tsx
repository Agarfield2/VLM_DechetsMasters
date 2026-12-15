import { render, screen, within } from '@testing-library/react'
import { beforeEach, vi } from 'vitest'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import App from './App'
import { AuthProvider } from './contexts/AuthContext'

function renderAt(path: string) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <AuthProvider>
        <App />
      </AuthProvider>
    </MemoryRouter>,
  )
}

beforeEach(() => {
  localStorage.clear()
  // Les pages qui interrogent l'API ne sont pas l'objet de ces tests : reponse vide
  vi.stubGlobal('fetch', vi.fn(() => Promise.resolve(new Response(JSON.stringify({ count: 0, cards: [], families: [], rarities: [] })))))
})

describe('navigation', () => {
  it("affiche la page d'accueil avec le pitch", () => {
    renderAt('/')
    expect(
      screen.getByRole('heading', { level: 1, name: /prochaines cartes à collectionner/i }),
    ).toBeInTheDocument()
    expect(screen.getByRole('link', { name: /scanner un déchet/i })).toHaveAttribute('href', '/scan')
  })

  it('propose les cinq liens principaux dans la navigation', () => {
    renderAt('/')
    const nav = screen.getByRole('navigation', { name: /navigation principale/i })
    for (const label of ['Accueil', 'Catalogue', 'Scan', 'Collection', 'Connexion']) {
      expect(nav).toHaveTextContent(label)
    }
  })

  it('navigue vers le catalogue au clic et marque le lien actif', async () => {
    const user = userEvent.setup()
    renderAt('/')
    const nav = screen.getByRole('navigation', { name: /navigation principale/i })
    await user.click(within(nav).getByRole('link', { name: /catalogue/i }))
    expect(screen.getByRole('heading', { name: 'Catalogue' })).toBeInTheDocument()
    expect(
      within(screen.getByRole('navigation', { name: /navigation principale/i })).getByRole('link', { name: /catalogue/i }),
    ).toHaveAttribute('aria-current', 'page')
  })

  it('affiche une page 404 pour une route inconnue', () => {
    renderAt('/nimportequoi')
    expect(screen.getByRole('heading', { name: /page introuvable/i })).toBeInTheDocument()
  })

  it('affiche des cartes avec leur rareté sur la page d\'accueil', () => {
    renderAt('/')
    expect(screen.getByText('Légendaire')).toBeInTheDocument()
    expect(screen.getAllByText('Commune').length).toBeGreaterThanOrEqual(2)
  })
})
