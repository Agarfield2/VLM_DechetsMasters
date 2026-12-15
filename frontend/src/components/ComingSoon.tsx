import type { ReactNode } from 'react'

interface Props {
  icon: string
  title: string
  children: ReactNode
}

/** Page provisoire d'une section livree dans un prochain sprint. */
export default function ComingSoon({ icon, title, children }: Props) {
  return (
    <section className="placeholder">
      <div className="placeholder__icon" aria-hidden="true">{icon}</div>
      <h1>{title}</h1>
      <p>{children}</p>
    </section>
  )
}
