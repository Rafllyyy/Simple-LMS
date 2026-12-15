import { useState } from 'react'
import Button from '@/components/ui/Button'
import Card from '@/components/ui/Card'
import Input from '@/components/ui/Input'
import Label from '@/components/ui/Label'
import Textarea from '@/components/ui/Textarea'
import { api } from '@/utils/api'
import { formatDateTime } from '@/utils/format'

export default function AnnouncementsTab({ course, canManage, onRefresh }) {
  const [open, setOpen] = useState(false)
  const [form, setForm] = useState({ title: '', body: '' })
  const [editing, setEditing] = useState(null)
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)
  const [deleting, setDeleting] = useState(null)

  const reset = () => {
    setForm({ title: '', body: '' })
    setEditing(null)
  }

  const handleSubmit = async (event) => {
    event.preventDefault()
    setSaving(true)
    setError('')
    try {
      if (editing) {
        await api.updateAnnouncement(editing.id, form)
        setEditing(null)
      } else {
        await api.addAnnouncement(course.id, form)
        setOpen(false)
      }
      setForm({ title: '', body: '' })
      onRefresh()
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  const startEdit = (announcement) => {
    setEditing(announcement)
    setForm({ title: announcement.title, body: announcement.body })
    setOpen(true)
    setError('')
  }

  const handleDelete = async (announcement) => {
    if (!window.confirm(`Hapus pengumuman "${announcement.title}"?`)) return
    setDeleting(announcement.id)
    setError('')
    try {
      await api.deleteAnnouncement(announcement.id)
      onRefresh()
    } catch (err) {
      setError(err.message)
    } finally {
      setDeleting(null)
    }
  }

  return (
    <div>
      <div className="flex items-center justify-between gap-3">
        <h2 className="text-base font-semibold text-gray-900">Pengumuman</h2>
        {canManage && (
          <Button
            size="sm"
            onClick={() => {
              if (open && !editing) {
                setOpen(false)
              } else {
                reset()
                setOpen(true)
              }
            }}
          >
            {open && !editing ? 'Tutup Form' : '+ Buat Pengumuman'}
          </Button>
        )}
      </div>

      {error && (
        <p role="alert" className="mt-3 rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
          {error}
        </p>
      )}

      {open && canManage && (
        <Card className="mt-3 p-4">
          <form onSubmit={handleSubmit} className="space-y-3">
            <p className="text-sm font-semibold text-gray-700">
              {editing ? 'Edit Pengumuman' : 'Pengumuman Baru'}
            </p>
            <div>
              <Label htmlFor="announcement-title">Judul</Label>
              <Input
                id="announcement-title"
                value={form.title}
                onChange={(event) => setForm({ ...form, title: event.target.value })}
                required
              />
            </div>
            <div>
              <Label htmlFor="announcement-body">Isi</Label>
              <Textarea
                id="announcement-body"
                rows={4}
                value={form.body}
                onChange={(event) => setForm({ ...form, body: event.target.value })}
                required
              />
            </div>
            <div className="flex gap-2">
              <Button type="submit" size="sm" disabled={saving}>
                {saving ? 'Menyimpan...' : editing ? 'Perbarui' : 'Simpan Pengumuman'}
              </Button>
              {editing && (
                <Button
                  type="button"
                  size="sm"
                  variant="secondary"
                  onClick={() => {
                    reset()
                    setOpen(false)
                  }}
                >
                  Batal
                </Button>
              )}
            </div>
          </form>
        </Card>
      )}

      <div className="mt-3 space-y-3">
        {course.announcements.length === 0 && (
          <p className="text-sm text-gray-600">Belum ada pengumuman.</p>
        )}
        {course.announcements.map((announcement) => (
          <Card key={announcement.id} className="p-4">
            <div className="flex flex-wrap items-start justify-between gap-2">
              <h3 className="font-semibold text-gray-900">{announcement.title}</h3>
              <div className="flex items-center gap-2">
                <span className="text-xs text-gray-500">
                  {formatDateTime(announcement.created_at)}
                </span>
                {canManage && (
                  <>
                    <Button size="sm" variant="secondary" onClick={() => startEdit(announcement)}>
                      Edit
                    </Button>
                    <Button
                      size="sm"
                      variant="danger"
                      disabled={deleting === announcement.id}
                      onClick={() => handleDelete(announcement)}
                    >
                      {deleting === announcement.id ? '...' : 'Hapus'}
                    </Button>
                  </>
                )}
              </div>
            </div>
            <p className="mt-1 text-xs text-gray-600">oleh {announcement.author.fullname}</p>
            <p className="mt-2 text-sm whitespace-pre-line text-gray-700">{announcement.body}</p>
          </Card>
        ))}
      </div>
    </div>
  )
}
