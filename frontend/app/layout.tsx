import '@/styles/globals.css';
import { AuthProvider } from '@/lib/auth';
import type { Metadata } from 'next';

export const metadata: Metadata = {
  title: 'CarbonTrace - Track Your Carbon Footprint',
  description: 'Understand, track, and reduce your environmental impact with CarbonTrace.',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>
        <AuthProvider>{children}</AuthProvider>
      </body>
    </html>
  );
}
