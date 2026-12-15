import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import Badge from '@/components/Badge'
import Button from '@/components/ui/Button'
import Card from '@/components/ui/Card'
import { api } from '@/utils/api'
import { formatDateTime } from '@/utils/format'

const KIND_TONES = {
  announcement: 'dosen',
  content: 'neutral',
  assignment: 'warning',
  quiz: 'dosen',
  grade: 'success',
  forum: 'mahasiswa',
  enrollment: 'neutral',
  system: 'neutral',
}

function announceUpdate() {
  window.dispatchEvent(new Event('lms:notifications-updated'))
}

export default function Notifications() {
  const navigate = useNavigate()
  const [items, setItems] = useState([])
  const [unread, setUnread] = useState(0)
  const [filter, setFilter] = useState('all')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')

  useEffect(() => {
    let active = true
    api
      .notifications(filter === 'unread' ? '?unread=1' : '')
      .then((data) => {
        if (!active) return
        setItems(data.notifications)
        setUnread(data.unread_count)
      })
      .catch((err) => {
        if (active) setError(err.message)
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [filter])

  const changeFilter = (key) => {
    if (key === filter) return
    setLoading(true)
    setError('')
    setFilter(key)
  }

  const markRead = async (item) => {
    if (item.is_read) return
    const data = await api.readNotification(item.id)
    setItems((previous) =>
      filter === 'unread'
        ? previous.filter((n) => n.id !== item.id)
        : previous.map((n) => (n.id === item.id ? data.notification : n)),
    )
    setUnread(data.unread_count)
    announceUpdate()
  }

  const handleOpen = async (item) => {
    setError('')
    try {
      await markRead(item)
      if (item.url) navigate(item.url)
    } catch (err) {
      setError(err.message)
    }
  }

  const handleRead = async (item) => {
    setError('')
    try {
      await markRead(item)
    } catch (err) {
      setError(err.message)
    }
  }

  const handleReadAll = async () => {
    setError('')
    try {
      const data = await api.readAllNotifications()
      setItems((previous) => previous.map((n) => ({ ...n, is_read: true })))
      setUnread(data.unread_count)
      setNotice('Semua notifikasi ditandai sudah dibaca.')
      announceUpdate()
    } catch (err) {
      setError(err.message)
    }
  }

  const handleDelete = async (item) => {
    if (!window.confirm('Hapus notifikasi ini?')) return
    setError('')
    try {
      await api.deleteNotification(item.id)
      setItems((previous) => previous.filter((n) => n.id !== item.id))
      if (!item.is_read) setUnread((value) => Math.max(value - 1, 0))
      announceUpdate()
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <div>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-gray-900">Notifikasi</h1>
          <p className="text-sm text-gray-600">
            {unread > 0
              ? `${unread} notifikasi belum dibaca.`
              : 'Semua notifikasi sudah dibaca.'}
          </p>
        </div>
        <Button
          size="sm"
          variant="secondary"
          onClick={handleReadAll}
          disabled={unread === 0}
        >
          Tandai semua dibaca
        </Button>
      </div>

      {notice && (
        <p
          role="status"
          className="mt-3 rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm text-emerald-700"
        >
          {notice}
        </p>
      )}
      {error && (
        <p
          role="alert"
          className="mt-3 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700"
        >
          {error}
        </p>
      )}

      <div className="mt-4 flex gap-1 border-b border-gray-200 pb-px">
        {[
          { key: 'all', label: 'Semua' },
          { key: 'unread', label: `Belum dibaca${unread ? ` (${unread})` : ''}` },
        ].map((option) => (
          <button
            key={option.key}
            type="button"
            aria-pressed={filter === option.key}
            onClick={() => changeFilter(option.key)}
            className={`min-h-10 rounded-t-lg px-3 text-sm font-medium transition-colors ${
              filter === option.key
                ? 'border-b-2 border-sky-700 bg-white text-sky-700'
                : 'text-gray-600 hover:bg-gray-100'
            }`}
          >
            {option.label}
          </button>
        ))}
      </div>

      <div className="mt-4 space-y-2">
        {loading && <p className="text-sm text-gray-600">Memuat notifikasi...</p>}
        {!loading && items.length === 0 && (
          <Card className="p-6 text-center text-sm text-gray-600">
            Tidak ada notifikasi.
          </Card>
        )}
        {!loading &&
          items.map((item) => (
            <Card
              key={item.id}
              className={`p-4 ${
                item.is_read
                  ? ''
                  : 'border-l-4 border-l-sky-600 bg-sky-50/60'
              }`}
            >
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div className="min-w-0">
                  <div className="flex flex-wrap items-center gap-2">
                    <Badge tone={KIND_TONES[item.kind] || 'neutral'}>
                      {item.kind_label}
                    </Badge>
                    {!item.is_read && (
                      <span className="text-xs font-semibold text-sky-700">
                        Belum dibaca
                      </span>
                    )}
                    <span className="text-xs text-gray-500">
                      {formatDateTime(item.created_at)}
                    </span>
                  </div>
                  <h2 className="mt-1 font-semibold break-words text-gray-900">
                    {item.title}
                  </h2>
                  {item.message && (
                    <p className="mt-1 text-sm whitespace-pre-line break-words text-gray-700">
                      {item.message}
                    </p>
                  )}
                  <p className="mt-1 text-xs text-gray-500">
                    {item.course?.name && <span>{item.course.name}</span>}
                    {item.actor?.fullname && (
                      <span>
                        {item.course?.name ? ' · ' : ''}
                        dari {item.actor.fullname}
                      </span>
                    )}
                  </p>
                </div>
                <div className="flex shrink-0 flex-wrap gap-2">
                  {item.url && (
                    <Button size="sm" onClick={() => handleOpen(item)}>
                      Buka
                    </Button>
                  )}
                  {!item.is_read && (
                    <Button
                      size="sm"
                      variant="secondary"
                      onClick={() => handleRead(item)}
                    >
                      Tandai dibaca
                    </Button>
                  )}
                  <Button
                    size="sm"
                    variant="danger"
                    onClick={() => handleDelete(item)}
                  >
                    Hapus
                  </Button>
                </div>
              </div>
            </Card>
          ))}
      </div>
    </div>
  )
}
