import { Outlet } from 'react-router-dom'

export default function AuthLayout() {
  return (
    <main className="flex min-h-dvh items-center justify-center bg-sky-50 px-4 py-8">
      <Outlet />
    </main>
  )
}