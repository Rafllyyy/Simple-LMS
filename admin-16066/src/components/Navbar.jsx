import { useEffect, useState } from 'react'
import { NavLink, useNavigate } from 'react-router-dom'
import Button from '@/components/ui/Button'
import { APP_NAME } from '@/data/dosen'
import { api } from '@/utils/api'
import { clearSession, getUser } from '@/utils/session'

const BASE_MENU = [
  { to: '/admin/dashboard', label: 'Dashboard' },
  { to: '/admin/courses', label: 'Mata Kuliah' },
]

const linkClass = ({ isActive }) =>
  `inline-flex min-h-11 items-center rounded-md px-3 text-sm font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-white sm:min-h-9 ${
    isActive ? 'bg-sky-900 text-white' : 'text-sky-50 hover:bg-sky-800'
  }`

export default function Navbar() {
  const navigate = useNavigate()
  const user = getUser()
  const [unread, setUnread] = useState(0)
  const menu = [
    ...BASE_MENU,
    { to: '/admin/notifications', label: 'Notifikasi', badge: unread },
    ...(user?.role === 'admin' ? [{ to: '/admin/users', label: 'Pengguna' }] : []),
    { to: '/admin/profile', label: 'Profil' },
  ]

  useEffect(() => {
    let active = true
    const refresh = () => {
      api
        .notifications('?limit=1')
        .then((data) => {
          if (active) setUnread(data.unread_count || 0)
        })
        .catch(() => {
          // Abaikan kegagalan polling; badge akan dicoba lagi nanti.
        })
    }
    refresh()
    const timer = window.setInterval(refresh, 30000)
    window.addEventListener('lms:notifications-updated', refresh)
    return () => {
      active = false
      window.clearInterval(timer)
      window.removeEventListener('lms:notifications-updated', refresh)
    }
  }, [])

  const handleLogout = async () => {
    try {
      await api.logout()
    } catch {
      // Token mungkin sudah tidak valid; tetap bersihkan sesi lokal.
    }
    clearSession()
    navigate('/', { replace: true })
  }

  return (
    <header className="bg-sky-700">
      <div className="mx-auto flex max-w-5xl flex-wrap items-center gap-x-4 gap-y-2 px-4 py-2">
        <span className="text-sm font-bold text-white">{APP_NAME}</span>
        <nav aria-label="Menu utama" className="flex gap-1">
          {menu.map((item) => (
            <NavLink key={item.to} to={item.to} className={linkClass}>
              {item.label}
              {item.badge > 0 && (
                <span
                  className="ml-1.5 inline-flex min-w-5 items-center justify-center rounded-full bg-red-500 px-1.5 text-[10px] font-bold text-white"
                  aria-label={`${item.badge} belum dibaca`}
                >
                  {item.badge > 99 ? '99+' : item.badge}
                </span>
              )}
            </NavLink>
          ))}
        </nav>
        <div className="ml-auto flex items-center gap-2">
          {user && (
            <div className="hidden items-center gap-2 sm:flex">
              <span className="max-w-40 truncate text-sm text-sky-50">{user.fullname}</span>
              <span className="rounded-full bg-sky-900/70 px-2.5 py-0.5 text-xs font-semibold text-sky-50">
                {user.role_label}
              </span>
            </div>
          )}
          <Button variant="light" size="sm" onClick={handleLogout}>
            Logout
          </Button>
        </div>
      </div>
    </header>
  )
}
