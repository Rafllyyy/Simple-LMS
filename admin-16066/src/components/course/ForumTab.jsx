import { useEffect, useState } from 'react'
import Button from '@/components/ui/Button'
import Card from '@/components/ui/Card'
import Input from '@/components/ui/Input'
import Label from '@/components/ui/Label'
import Textarea from '@/components/ui/Textarea'
import { api } from '@/utils/api'
import { formatDateTime } from '@/utils/format'
import { getUser } from '@/utils/session'

function TopicDetail({ topicId, canModerate, onReplied }) {
  const [topic, setTopic] = useState(null)
  const [error, setError] = useState('')
  const [reply, setReply] = useState('')
  const [sending, setSending] = useState(false)
  const [version, setVersion] = useState(0)
  const [editingPost, setEditingPost] = useState(null)
  const [editBody, setEditBody] = useState('')
  const currentUser = getUser()

  useEffect(() => {
    let active = true
    api
      .forum(topicId)
      .then((data) => {
        if (active) setTopic(data.topic)
      })
      .catch((err) => {
        if (active) setError(err.message)
      })
    return () => {
      active = false
    }
  }, [topicId, version])

  const handleReply = async (event) => {
    event.preventDefault()
    setSending(true)
    setError('')
    try {
      await api.replyTopic(topicId, reply)
      setReply('')
      setVersion((current) => current + 1)
      onReplied?.()
    } catch (err) {
      setError(err.message)
    } finally {
      setSending(false)
    }
  }

  const handleUpdatePost = async (id) => {
    setSending(true)
    setError('')
    try {
      await api.updateReply(id, editBody)
      setEditingPost(null)
      setVersion((current) => current + 1)
    } catch (err) {
      setError(err.message)
    } finally {
      setSending(false)
    }
  }

  const handleDeletePost = async (id) => {
    if (!window.confirm('Hapus balasan ini?')) return
    setSending(true)
    setError('')
    try {
      await api.deleteReply(id)
      setVersion((current) => current + 1)
      onReplied?.()
    } catch (err) {
      setError(err.message)
    } finally {
      setSending(false)
    }
  }

  return (
    <div className="mt-3 rounded-lg border border-gray-200 bg-gray-50 p-3">
      {error && <p className="text-sm text-red-700">{error}</p>}
      {!topic && !error && <p className="text-sm text-gray-600">Memuat diskusi...</p>}
      {topic && (
        <>
          <div className="rounded-lg bg-white p-3">
            <p className="text-xs text-gray-500">
              <span className="font-semibold text-gray-700">{topic.author.fullname}</span> ·{' '}
              {formatDateTime(topic.created_at)}
            </p>
            <p className="mt-1 text-sm whitespace-pre-line text-gray-700">{topic.body}</p>
          </div>

          <div className="mt-2 space-y-2">
            {topic.replies.length === 0 && (
              <p className="text-sm text-gray-600">Belum ada balasan.</p>
            )}
            {topic.replies.map((item) => (
              <div key={item.id} className="rounded-lg bg-white p-3">
                <div className="flex items-start justify-between gap-2">
                  <p className="text-xs text-gray-500">
                    <span className="font-semibold text-gray-700">{item.author.fullname}</span> ·{' '}
                    {formatDateTime(item.created_at)}
                  </p>
                  {(canModerate || item.author?.id === currentUser?.id) && (
                    <span className="flex shrink-0 gap-1">
                      <button
                        type="button"
                        onClick={() => {
                          setEditingPost(item.id)
                          setEditBody(item.body)
                        }}
                        className="text-xs font-semibold text-sky-700 hover:underline"
                      >
                        Edit
                      </button>
                      <button
                        type="button"
                        onClick={() => handleDeletePost(item.id)}
                        className="text-xs font-semibold text-red-700 hover:underline"
                      >
                        Hapus
                      </button>
                    </span>
                  )}
                </div>
                {editingPost === item.id ? (
                  <div className="mt-1 flex gap-2">
                    <Input
                      aria-label="Edit balasan"
                      value={editBody}
                      onChange={(event) => setEditBody(event.target.value)}
                    />
                    <Button size="sm" disabled={sending} onClick={() => handleUpdatePost(item.id)}>
                      Simpan
                    </Button>
                    <Button size="sm" variant="secondary" onClick={() => setEditingPost(null)}>
                      Batal
                    </Button>
                  </div>
                ) : (
                  <p className="mt-1 text-sm whitespace-pre-line text-gray-700">{item.body}</p>
                )}
              </div>
            ))}
          </div>

          <form onSubmit={handleReply} className="mt-3 flex gap-2">
            <Input
              aria-label="Tulis balasan"
              placeholder="Tulis balasan..."
              value={reply}
              onChange={(event) => setReply(event.target.value)}
              required
            />
            <Button type="submit" size="sm" disabled={sending}>
              {sending ? 'Mengirim...' : 'Balas'}
            </Button>
          </form>
        </>
      )}
    </div>
  )
}

export default function ForumTab({ course, canManage, onRefresh }) {
  const [open, setOpen] = useState(false)
  const [form, setForm] = useState({ title: '', body: '' })
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)
  const [expanded, setExpanded] = useState(null)
  const [editTarget, setEditTarget] = useState(null)
  const [editForm, setEditForm] = useState({ title: '', body: '' })
  const [editError, setEditError] = useState('')
  const currentUser = getUser()

  const handleSubmit = async (event) => {
    event.preventDefault()
    setSaving(true)
    setError('')
    try {
      await api.createTopic(course.id, form)
      setForm({ title: '', body: '' })
      setOpen(false)
      onRefresh()
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  const startEdit = (topic) => {
    setEditTarget(topic)
    setEditForm({ title: topic.title, body: topic.body })
    setEditError('')
  }

  const handleUpdate = async (event) => {
    event.preventDefault()
    setSaving(true)
    setEditError('')
    try {
      await api.updateTopic(editTarget.id, editForm)
      setEditTarget(null)
      onRefresh()
    } catch (err) {
      setEditError(err.message)
    } finally {
      setSaving(false)
    }
  }

  const handleDelete = async (topic) => {
    if (!window.confirm(`Hapus topik "${topic.title}" beserta balasannya?`)) return
    setError('')
    try {
      await api.deleteTopic(topic.id)
      onRefresh()
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <div>
      <div className="flex items-center justify-between gap-3">
        <h2 className="text-base font-semibold text-gray-900">Forum Diskusi</h2>
        <Button size="sm" onClick={() => setOpen((value) => !value)}>
          {open ? 'Tutup Form' : '+ Buat Topik'}
        </Button>
      </div>

      {error && (
        <p role="alert" className="mt-3 rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
          {error}
        </p>
      )}

      {open && (
        <Card className="mt-3 p-4">
          <form onSubmit={handleSubmit} className="space-y-3">
            <div>
              <Label htmlFor="topic-title">Judul Topik</Label>
              <Input
                id="topic-title"
                value={form.title}
                onChange={(event) => setForm({ ...form, title: event.target.value })}
                required
              />
            </div>
            <div>
              <Label htmlFor="topic-body">Isi</Label>
              <Textarea
                id="topic-body"
                rows={3}
                value={form.body}
                onChange={(event) => setForm({ ...form, body: event.target.value })}
                required
              />
            </div>
            <Button type="submit" size="sm" disabled={saving}>
              {saving ? 'Menyimpan...' : 'Buat Topik'}
            </Button>
          </form>
        </Card>
      )}

      {editTarget && (
        <Card className="mt-3 p-4">
          <form onSubmit={handleUpdate} className="space-y-3">
            <p className="text-sm font-semibold text-gray-700">Edit Topik</p>
            {editError && (
              <p role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
                {editError}
              </p>
            )}
            <div>
              <Label htmlFor="edit-topic-title">Judul Topik</Label>
              <Input
                id="edit-topic-title"
                value={editForm.title}
                onChange={(event) => setEditForm({ ...editForm, title: event.target.value })}
                required
              />
            </div>
            <div>
              <Label htmlFor="edit-topic-body">Isi</Label>
              <Textarea
                id="edit-topic-body"
                rows={3}
                value={editForm.body}
                onChange={(event) => setEditForm({ ...editForm, body: event.target.value })}
                required
              />
            </div>
            <div className="flex gap-2">
              <Button type="submit" size="sm" disabled={saving}>
                {saving ? 'Menyimpan...' : 'Simpan Perubahan'}
              </Button>
              <Button type="button" size="sm" variant="secondary" onClick={() => setEditTarget(null)}>
                Batal
              </Button>
            </div>
          </form>
        </Card>
      )}

      <div className="mt-3 space-y-3">
        {course.forum_topics.length === 0 && (
          <p className="text-sm text-gray-600">Belum ada topik diskusi.</p>
        )}
        {course.forum_topics.map((topic) => (
          <Card key={topic.id} className="p-4">
            <div className="flex flex-wrap items-start justify-between gap-2">
              <div>
                <h3 className="font-semibold text-gray-900">{topic.title}</h3>
                <p className="mt-0.5 text-xs text-gray-500">
                  {topic.author.fullname} · {formatDateTime(topic.created_at)}
                </p>
              </div>
              <div className="flex flex-wrap items-center gap-2">
                {(canManage || topic.author?.id === currentUser?.id) && (
                  <>
                    <Button size="sm" variant="secondary" onClick={() => startEdit(topic)}>
                      Edit
                    </Button>
                    <Button size="sm" variant="danger" onClick={() => handleDelete(topic)}>
                      Hapus
                    </Button>
                  </>
                )}
                <Button
                  size="sm"
                  variant="secondary"
                  onClick={() => setExpanded(expanded === topic.id ? null : topic.id)}
                >
                  {expanded === topic.id ? 'Tutup' : `${topic.reply_count} balasan`}
                </Button>
              </div>
            </div>
            <p className="mt-2 text-sm whitespace-pre-line text-gray-700">{topic.body}</p>
            {expanded === topic.id && (
              <TopicDetail
                topicId={topic.id}
                canModerate={canManage}
                onReplied={onRefresh}
              />
            )}
          </Card>
        ))}
      </div>
    </div>
  )
}
