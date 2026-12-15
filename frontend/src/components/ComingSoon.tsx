import type { ReactNode } from 'react'

interface Props {
  icon: ReactNode
  title: string
  children: ReactNode
}

/** Page provisoire ou d'erreur : une icone, un titre, un message. */
export default function ComingSoon({ icon, title, children }: Props) {
  return (
    <section className="placeholder">
      <div className="placeholder__icon" aria-hidden="true">{icon}</div>
      <h1>{title}</h1>
      <p>{children}</p>
    </section>
  )
}
