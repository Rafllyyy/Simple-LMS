import { useEffect, useState } from 'react'
import Button from '@/components/ui/Button'
import Card from '@/components/ui/Card'
import Input from '@/components/ui/Input'
import Label from '@/components/ui/Label'
import Textarea from '@/components/ui/Textarea'
import { api } from '@/utils/api'
import { formatDateTime } from '@/utils/format'
import { getUser } from '@/utils/session'

function Comments({ contentId, canComment, canModerate, onCommented }) {
  const [comments, setComments] = useState(null)
  const [value, setValue] = useState('')
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)
  const [version, setVersion] = useState(0)
  const [editingId, setEditingId] = useState(null)
  const [editValue, setEditValue] = useState('')
  const currentUser = getUser()

  useEffect(() => {
    let active = true
    api
      .comments(contentId)
      .then((data) => {
        if (active) setComments(data.comments)
      })
      .catch((err) => {
        if (active) setError(err.message)
      })
    return () => {
      active = false
    }
  }, [contentId, version])

  const handleSubmit = async (event) => {
    event.preventDefault()
    setSaving(true)
    setError('')
    try {
      await api.addComment(contentId, value)
      setValue('')
      setVersion((current) => current + 1)
      onCommented?.()
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  const handleUpdate = async (id) => {
    setSaving(true)
    setError('')
    try {
      await api.updateComment(id, editValue)
      setEditingId(null)
      setVersion((current) => current + 1)
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  const handleDelete = async (id) => {
    if (!window.confirm('Hapus komentar ini?')) return
    setSaving(true)
    setError('')
    try {
      await api.deleteComment(id)
      setVersion((current) => current + 1)
      onCommented?.()
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="mt-3 rounded-lg border border-gray-200 bg-gray-50 p-3">
      <p className="text-xs font-semibold tracking-wide text-gray-500 uppercase">Diskusi Materi</p>
      {error && <p className="mt-2 text-sm text-red-700">{error}</p>}
      {comments === null && !error && <p className="mt-2 text-sm text-gray-600">Memuat diskusi...</p>}
      {comments && comments.length === 0 && (
        <p className="mt-2 text-sm text-gray-600">Belum ada komentar.</p>
      )}
      {comments && comments.length > 0 && (
        <ul className="mt-2 space-y-2">
          {comments.map((comment) => (
            <li key={comment.id} className="rounded-md bg-white px-3 py-2 text-sm">
              <div className="flex items-start justify-between gap-2">
                <p className="text-xs text-gray-500">
                  <span className="font-semibold text-gray-700">{comment.author.fullname}</span>{' '}
                  · {formatDateTime(comment.created_at)}
                </p>
                {(canModerate || comment.author?.id === currentUser?.id) && (
                  <span className="flex shrink-0 gap-1">
                    <button
                      type="button"
                      onClick={() => {
                        setEditingId(comment.id)
                        setEditValue(comment.body)
                      }}
                      className="text-xs font-semibold text-sky-700 hover:underline"
                    >
                      Edit
                    </button>
                    <button
                      type="button"
                      onClick={() => handleDelete(comment.id)}
                      className="text-xs font-semibold text-red-700 hover:underline"
                    >
                      Hapus
                    </button>
                  </span>
                )}
              </div>
              {editingId === comment.id ? (
                <div className="mt-1 flex gap-2">
                  <Input
                    aria-label="Edit komentar"
                    value={editValue}
                    onChange={(event) => setEditValue(event.target.value)}
                  />
                  <Button size="sm" disabled={saving} onClick={() => handleUpdate(comment.id)}>
                    Simpan
                  </Button>
                  <Button size="sm" variant="secondary" onClick={() => setEditingId(null)}>
                    Batal
                  </Button>
                </div>
              ) : (
                <p className="mt-0.5 text-gray-700">{comment.body}</p>
              )}
            </li>
          ))}
        </ul>
      )}
      {canComment && (
        <form onSubmit={handleSubmit} className="mt-3 flex gap-2">
          <Input
            aria-label="Tulis komentar"
            placeholder="Tulis komentar..."
            value={value}
            onChange={(event) => setValue(event.target.value)}
            required
          />
          <Button type="submit" size="sm" disabled={saving}>
            Kirim
          </Button>
        </form>
      )}
    </div>
  )
}

export default function ContentsTab({ course, canManage, onRefresh }) {
  const [open, setOpen] = useState(false)
  const [expanded, setExpanded] = useState(null)
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)
  const [editTarget, setEditTarget] = useState(null)
  const [editSaving, setEditSaving] = useState(false)
  const [editError, setEditError] = useState('')

  const handleSubmit = async (event) => {
    event.preventDefault()
    const formEl = event.currentTarget
    setSaving(true)
    setError('')
    try {
      await api.addContent(course.id, new FormData(formEl))
      formEl.reset()
      setOpen(false)
      onRefresh()
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  const handleUpdate = async (event) => {
    event.preventDefault()
    const formEl = event.currentTarget
    setEditSaving(true)
    setEditError('')
    try {
      await api.updateContent(editTarget.id, new FormData(formEl))
      setEditTarget(null)
      onRefresh()
    } catch (err) {
      setEditError(err.message)
    } finally {
      setEditSaving(false)
    }
  }

  const handleDelete = async (content) => {
    if (!window.confirm(`Hapus materi "${content.name}"?`)) return
    setError('')
    try {
      await api.deleteContent(content.id)
      onRefresh()
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <div>
      <div className="flex items-center justify-between gap-3">
        <h2 className="text-base font-semibold text-gray-900">Materi Pembelajaran</h2>
        {canManage && (
          <Button size="sm" onClick={() => setOpen((value) => !value)}>
            {open ? 'Tutup Form' : '+ Tambah Materi'}
          </Button>
        )}
      </div>

      {open && canManage && (
        <Card className="mt-3 p-4">
          <form onSubmit={handleSubmit} className="space-y-3">
            {error && (
              <p role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
                {error}
              </p>
            )}
            <div className="grid gap-3 sm:grid-cols-2">
              <div>
                <Label htmlFor="content-name">Judul Materi</Label>
                <Input id="content-name" name="name" required />
              </div>
              <div>
                <Label htmlFor="content-order">Urutan</Label>
                <Input id="content-order" name="order" type="number" min="0" defaultValue="0" />
              </div>
            </div>
            <div>
              <Label htmlFor="content-description">Deskripsi</Label>
              <Textarea id="content-description" name="description" rows={3} />
            </div>
            <div className="grid gap-3 sm:grid-cols-2">
              <div>
                <Label htmlFor="content-video">URL Video (opsional)</Label>
                <Input id="content-video" name="video_url" type="url" placeholder="https://..." />
              </div>
              <div>
                <Label htmlFor="content-file">Lampiran (opsional)</Label>
                <Input id="content-file" name="file_attachment" type="file" />
              </div>
            </div>
            <Button type="submit" size="sm" disabled={saving}>
              {saving ? 'Menyimpan...' : 'Simpan Materi'}
            </Button>
          </form>
        </Card>
      )}

      {error && (
        <p role="alert" className="mt-3 rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
          {error}
        </p>
      )}

      <div className="mt-3 space-y-3">
        {course.contents.length === 0 && (
          <p className="text-sm text-gray-600">Belum ada materi.</p>
        )}
        {course.contents.map((content, index) => (
          <Card key={content.id} className="p-4">
            {editTarget?.id === content.id ? (
              <form onSubmit={handleUpdate} className="space-y-3">
                {editError && (
                  <p role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
                    {editError}
                  </p>
                )}
                <div className="grid gap-3 sm:grid-cols-2">
                  <div>
                    <Label htmlFor={`edit-content-name-${content.id}`}>Judul Materi</Label>
                    <Input
                      id={`edit-content-name-${content.id}`}
                      name="name"
                      defaultValue={content.name}
                      required
                    />
                  </div>
                  <div>
                    <Label htmlFor={`edit-content-order-${content.id}`}>Urutan</Label>
                    <Input
                      id={`edit-content-order-${content.id}`}
                      name="order"
                      type="number"
                      min="0"
                      defaultValue={content.order}
                    />
                  </div>
                </div>
                <div>
                  <Label htmlFor={`edit-content-description-${content.id}`}>Deskripsi</Label>
                  <Textarea
                    id={`edit-content-description-${content.id}`}
                    name="description"
                    rows={3}
                    defaultValue={content.description}
                  />
                </div>
                <div className="grid gap-3 sm:grid-cols-2">
                  <div>
                    <Label htmlFor={`edit-content-video-${content.id}`}>URL Video</Label>
                    <Input
                      id={`edit-content-video-${content.id}`}
                      name="video_url"
                      type="url"
                      defaultValue={content.video_url || ''}
                    />
                  </div>
                  <div>
                    <Label htmlFor={`edit-content-file-${content.id}`}>Ganti Lampiran</Label>
                    <Input
                      id={`edit-content-file-${content.id}`}
                      name="file_attachment"
                      type="file"
                    />
                  </div>
                </div>
                <div className="flex gap-2">
                  <Button type="submit" size="sm" disabled={editSaving}>
                    {editSaving ? 'Menyimpan...' : 'Simpan Perubahan'}
                  </Button>
                  <Button
                    type="button"
                    size="sm"
                    variant="secondary"
                    onClick={() => setEditTarget(null)}
                  >
                    Batal
                  </Button>
                </div>
              </form>
            ) : (
              <>
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <div>
                    <p className="text-xs text-gray-500">Materi {index + 1}</p>
                    <h3 className="font-semibold text-gray-900">{content.name}</h3>
                  </div>
                  <div className="flex flex-wrap items-center gap-2">
                    {content.file_url && (
                      <a
                        href={content.file_url}
                        target="_blank"
                        rel="noreferrer"
                        className="text-xs font-semibold text-sky-700 underline"
                      >
                        Unduh lampiran
                      </a>
                    )}
                    {canManage && (
                      <>
                        <Button
                          size="sm"
                          variant="secondary"
                          onClick={() => setEditTarget(content)}
                        >
                          Edit
                        </Button>
                        <Button size="sm" variant="danger" onClick={() => handleDelete(content)}>
                          Hapus
                        </Button>
                      </>
                    )}
                    <Button
                      size="sm"
                      variant="secondary"
                      onClick={() => setExpanded(expanded === content.id ? null : content.id)}
                    >
                      {expanded === content.id ? 'Tutup' : `Diskusi (${content.comment_count})`}
                    </Button>
                  </div>
                </div>
                <p className="mt-1 text-sm whitespace-pre-line text-gray-700">
                  {content.description}
                </p>
                {content.video_url && (
                  <a
                    href={content.video_url}
                    target="_blank"
                    rel="noreferrer"
                    className="mt-2 inline-block text-sm text-sky-700 underline"
                  >
                    Buka video materi
                  </a>
                )}
                {expanded === content.id && (
                  <Comments
                    contentId={content.id}
                    canComment
                    canModerate={canManage}
                    onCommented={onRefresh}
                  />
                )}
              </>
            )}
          </Card>
        ))}
      </div>
    </div>
  )
}
