import type { Metadata } from 'next'
import './globals.css'
import { Navigation } from '@/components/shared/Navigation'

export const metadata: Metadata = {
  title: 'Stakeholder Communication Extraction System',
  description: 'Extract and analyze stakeholder communications',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body>
        <div className="flex">
          <Navigation />
          <main className="flex-1 ml-64">
            {children}
          </main>
        </div>
      </body>
    </html>
  )
}
