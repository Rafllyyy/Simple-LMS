import { useState } from 'react'
import Badge from '@/components/Badge'
import Modal from '@/components/Modal'
import Button from '@/components/ui/Button'
import Card from '@/components/ui/Card'
import Input from '@/components/ui/Input'
import Label from '@/components/ui/Label'
import Textarea from '@/components/ui/Textarea'
import { api } from '@/utils/api'
import { formatDateTime, toDateTimeLocal } from '@/utils/format'

function SubmissionModal({ assignment, onClose, onSaved }) {
  const existing = assignment.my_submission
  const [text, setText] = useState(existing?.text || '')
  const [file, setFile] = useState(null)
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)

  const handleSubmit = async (event) => {
    event.preventDefault()
    setSaving(true)
    setError('')
    const formData = new FormData()
    formData.append('text', text)
    if (file) formData.append('file', file)
    try {
      await api.submitAssignment(assignment.id, formData)
      onSaved()
      onClose()
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  return (
    <Modal title={existing ? 'Perbarui Pengumpulan' : 'Kumpulkan Tugas'} onClose={onClose}>
      <form onSubmit={handleSubmit}>
        <div className="space-y-3 px-5 py-4">
          <p className="text-sm text-gray-600">{assignment.title}</p>
          {error && (
            <p role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
              {error}
            </p>
          )}
          <div>
            <Label htmlFor="submission-text">Jawaban / Catatan</Label>
            <Textarea
              id="submission-text"
              rows={5}
              value={text}
              onChange={(event) => setText(event.target.value)}
              placeholder="Tulis jawaban atau tautan pekerjaanmu..."
            />
          </div>
          <div>
            <Label htmlFor="submission-file">Lampiran (opsional)</Label>
            <Input
              id="submission-file"
              type="file"
              onChange={(event) => setFile(event.target.files?.[0] || null)}
            />
          </div>
          {existing?.file_url && (
            <a
              href={existing.file_url}
              target="_blank"
              rel="noreferrer"
              className="text-sm text-sky-700 underline"
            >
              Lampiran sebelumnya
            </a>
          )}
        </div>
        <div className="flex justify-end gap-2 border-t border-gray-200 px-5 py-3">
          <Button variant="secondary" onClick={onClose}>
            Batal
          </Button>
          <Button type="submit" disabled={saving}>
            {saving ? 'Mengirim...' : existing ? 'Perbarui' : 'Kumpulkan'}
          </Button>
        </div>
      </form>
    </Modal>
  )
}

function SubmissionRow({ submission, maxScore, onGraded }) {
  const [score, setScore] = useState(submission.score ?? '')
  const [feedback, setFeedback] = useState(submission.feedback || '')
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  const handleGrade = async () => {
    setSaving(true)
    setError('')
    try {
      await api.gradeSubmission(submission.id, {
        score: Number(score),
        feedback,
      })
      onGraded()
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="rounded-lg border border-gray-200 p-3">
      <div className="flex flex-wrap items-start justify-between gap-2">
        <div>
          <p className="text-sm font-semibold text-gray-900">
            {submission.member.user.fullname}
          </p>
          <p className="text-xs text-gray-500">
            {submission.member.user.nim_nip} · dikumpulkan {formatDateTime(submission.submitted_at)}
          </p>
        </div>
        {submission.score !== null && (
          <Badge tone="success">
            Nilai {submission.score} / {maxScore}
          </Badge>
        )}
        {submission.is_late && <Badge tone="danger">Terlambat</Badge>}
      </div>

      {submission.text && (
        <p className="mt-2 text-sm whitespace-pre-line text-gray-700">{submission.text}</p>
      )}
      {submission.file_url && (
        <a
          href={submission.file_url}
          target="_blank"
          rel="noreferrer"
          className="mt-1 inline-block text-sm text-sky-700 underline"
        >
          Buka lampiran
        </a>
      )}

      {error && <p className="mt-2 text-sm text-red-700">{error}</p>}

      <div className="mt-3 grid gap-2 sm:grid-cols-[7rem_1fr_auto] sm:items-end">
        <div>
          <Label htmlFor={`score-${submission.id}`}>Nilai</Label>
          <Input
            id={`score-${submission.id}`}
            type="number"
            min="0"
            max={maxScore}
            value={score}
            onChange={(event) => setScore(event.target.value)}
          />
        </div>
        <div>
          <Label htmlFor={`feedback-${submission.id}`}>Umpan balik</Label>
          <Input
            id={`feedback-${submission.id}`}
            value={feedback}
            onChange={(event) => setFeedback(event.target.value)}
            placeholder="Catatan untuk mahasiswa"
          />
        </div>
        <Button size="sm" onClick={handleGrade} disabled={saving || score === ''}>
          {saving ? 'Menyimpan...' : 'Nilai'}
        </Button>
      </div>
    </div>
  )
}

export default function AssignmentsTab({ course, canManage, onRefresh }) {
  const [open, setOpen] = useState(false)
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)
  const [submitTarget, setSubmitTarget] = useState(null)
  const [expanded, setExpanded] = useState(null)
  const [details, setDetails] = useState({})
  const [editTarget, setEditTarget] = useState(null)
  const [editError, setEditError] = useState('')
  const [editSaving, setEditSaving] = useState(false)

  const handleCreate = async (event) => {
    event.preventDefault()
    const formEl = event.currentTarget
    setSaving(true)
    setError('')
    const form = new FormData(formEl)
    try {
      await api.addAssignment(course.id, {
        title: form.get('title'),
        description: form.get('description'),
        due_date: form.get('due_date') || null,
        max_score: Number(form.get('max_score')),
      })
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
    const form = new FormData(event.currentTarget)
    setEditSaving(true)
    setEditError('')
    try {
      await api.updateAssignment(editTarget.id, {
        title: form.get('title'),
        description: form.get('description'),
        due_date: form.get('due_date') || null,
        max_score: Number(form.get('max_score')),
      })
      setEditTarget(null)
      onRefresh()
    } catch (err) {
      setEditError(err.message)
    } finally {
      setEditSaving(false)
    }
  }

  const handleDelete = async (assignment) => {
    if (!window.confirm(`Hapus tugas "${assignment.title}" beserta pengumpulannya?`)) return
    setError('')
    try {
      await api.deleteAssignment(assignment.id)
      onRefresh()
    } catch (err) {
      setError(err.message)
    }
  }

  const loadDetail = async (assignmentId) => {
    setDetails((current) => ({ ...current, [assignmentId]: { loading: true } }))
    try {
      const data = await api.assignment(assignmentId)
      setDetails((current) => ({ ...current, [assignmentId]: { assignment: data.assignment } }))
    } catch (err) {
      setDetails((current) => ({ ...current, [assignmentId]: { error: err.message } }))
    }
  }

  const toggleDetail = (assignmentId) => {
    if (expanded === assignmentId) {
      setExpanded(null)
      return
    }
    setExpanded(assignmentId)
    loadDetail(assignmentId)
  }

  return (
    <div>
      <div className="flex items-center justify-between gap-3">
        <h2 className="text-base font-semibold text-gray-900">Tugas</h2>
        {canManage && (
          <Button size="sm" onClick={() => setOpen((value) => !value)}>
            {open ? 'Tutup Form' : '+ Buat Tugas'}
          </Button>
        )}
      </div>

      {open && canManage && (
        <Card className="mt-3 p-4">
          <form onSubmit={handleCreate} className="space-y-3">
            {error && (
              <p role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
                {error}
              </p>
            )}
            <div className="grid gap-3 sm:grid-cols-2">
              <div>
                <Label htmlFor="assignment-title">Judul Tugas</Label>
                <Input id="assignment-title" name="title" required />
              </div>
              <div>
                <Label htmlFor="assignment-due">Batas Pengumpulan</Label>
                <Input id="assignment-due" name="due_date" type="datetime-local" />
              </div>
            </div>
            <div>
              <Label htmlFor="assignment-description">Instruksi</Label>
              <Textarea id="assignment-description" name="description" rows={3} />
            </div>
            <div className="sm:max-w-40">
              <Label htmlFor="assignment-max">Nilai Maksimal</Label>
              <Input id="assignment-max" name="max_score" type="number" min="1" defaultValue="100" />
            </div>
            <Button type="submit" size="sm" disabled={saving}>
              {saving ? 'Menyimpan...' : 'Simpan Tugas'}
            </Button>
          </form>
        </Card>
      )}

      {editTarget && (
        <Card className="mt-3 p-4">
          <form onSubmit={handleUpdate} className="space-y-3">
            <p className="text-sm font-semibold text-gray-700">Edit Tugas</p>
            {editError && (
              <p role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
                {editError}
              </p>
            )}
            <div className="grid gap-3 sm:grid-cols-2">
              <div>
                <Label htmlFor="edit-assignment-title">Judul Tugas</Label>
                <Input
                  id="edit-assignment-title"
                  name="title"
                  defaultValue={editTarget.title}
                  required
                />
              </div>
              <div>
                <Label htmlFor="edit-assignment-due">Batas Pengumpulan</Label>
                <Input
                  id="edit-assignment-due"
                  name="due_date"
                  type="datetime-local"
                  defaultValue={toDateTimeLocal(editTarget.due_date)}
                />
              </div>
            </div>
            <div>
              <Label htmlFor="edit-assignment-description">Instruksi</Label>
              <Textarea
                id="edit-assignment-description"
                name="description"
                rows={3}
                defaultValue={editTarget.description}
              />
            </div>
            <div className="sm:max-w-40">
              <Label htmlFor="edit-assignment-max">Nilai Maksimal</Label>
              <Input
                id="edit-assignment-max"
                name="max_score"
                type="number"
                min="1"
                defaultValue={editTarget.max_score}
              />
            </div>
            <div className="flex gap-2">
              <Button type="submit" size="sm" disabled={editSaving}>
                {editSaving ? 'Menyimpan...' : 'Simpan Perubahan'}
              </Button>
              <Button type="button" size="sm" variant="secondary" onClick={() => setEditTarget(null)}>
                Batal
              </Button>
            </div>
          </form>
        </Card>
      )}

      <div className="mt-3 space-y-3">
        {course.assignments.length === 0 && (
          <p className="text-sm text-gray-600">Belum ada tugas.</p>
        )}
        {course.assignments.map((assignment) => {
          const submission = assignment.my_submission
          const detail = details[assignment.id]
          const gradedCount = detail?.assignment?.submissions?.filter(
            (item) => item.score !== null,
          ).length

          return (
            <Card key={assignment.id} className="p-4">
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <h3 className="font-semibold text-gray-900">{assignment.title}</h3>
                  <p className="mt-0.5 text-xs text-gray-500">
                    Batas: {formatDateTime(assignment.due_date)} · Nilai maks {assignment.max_score}
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  {canManage && (
                    <>
                      <Button size="sm" variant="secondary" onClick={() => setEditTarget(assignment)}>
                        Edit
                      </Button>
                      <Button size="sm" variant="danger" onClick={() => handleDelete(assignment)}>
                        Hapus
                      </Button>
                    </>
                  )}
                  <Badge tone={assignment.is_overdue ? 'danger' : 'neutral'}>
                    {assignment.is_overdue ? 'Lewat batas' : 'Aktif'}
                  </Badge>
                </div>
              </div>

              <p className="mt-2 text-sm whitespace-pre-line text-gray-700">
                {assignment.description}
              </p>

              {canManage ? (
                <div className="mt-3 flex flex-wrap items-center gap-2">
                  <Badge tone="neutral">
                    {assignment.submission_count} / {assignment.member_count} terkumpul
                  </Badge>
                  <Badge tone="warning">{assignment.graded_count} dinilai</Badge>
                  <Button
                    size="sm"
                    variant="secondary"
                    onClick={() => toggleDetail(assignment.id)}
                  >
                    {expanded === assignment.id ? 'Tutup Pengumpulan' : 'Lihat Pengumpulan'}
                  </Button>
                </div>
              ) : submission ? (
                <div className="mt-3 rounded-lg border border-emerald-200 bg-emerald-50 p-3">
                  <p className="text-sm font-semibold text-emerald-800">
                    Sudah dikumpulkan {formatDateTime(submission.submitted_at)}
                    {submission.is_late && (
                      <Badge tone="danger" className="ml-2">
                        Terlambat
                      </Badge>
                    )}
                  </p>
                  {submission.score !== null ? (
                    <p className="mt-1 text-sm text-emerald-900">
                      Nilai: <strong>{submission.score}</strong> / {assignment.max_score}
                      {submission.feedback && ` — ${submission.feedback}`}
                    </p>
                  ) : (
                    <p className="mt-1 text-sm text-emerald-900">Belum dinilai dosen.</p>
                  )}
                  <Button
                    size="sm"
                    variant="secondary"
                    className="mt-2"
                    onClick={() => setSubmitTarget(assignment)}
                  >
                    Perbarui Jawaban
                  </Button>
                </div>
              ) : (
                <Button
                  size="sm"
                  className="mt-3"
                  onClick={() => setSubmitTarget(assignment)}
                >
                  Kumpulkan Tugas
                </Button>
              )}

              {canManage && expanded === assignment.id && (
                <div className="mt-3 space-y-2 border-t border-gray-200 pt-3">
                  {detail?.loading && <p className="text-sm text-gray-600">Memuat pengumpulan...</p>}
                  {detail?.error && <p className="text-sm text-red-700">{detail.error}</p>}
                  {detail?.assignment && detail.assignment.submissions.length === 0 && (
                    <p className="text-sm text-gray-600">Belum ada mahasiswa yang mengumpulkan.</p>
                  )}
                  {detail?.assignment?.submissions.map((item) => (
                    <SubmissionRow
                      key={item.id}
                      submission={item}
                      maxScore={assignment.max_score}
                      onGraded={() => {
                        loadDetail(assignment.id)
                        onRefresh()
                      }}
                    />
                  ))}
                  {detail?.assignment && (
                    <p className="text-xs text-gray-500">
                      {detail.assignment.submissions.length} pengumpulan, {gradedCount || 0} sudah dinilai.
                    </p>
                  )}
                </div>
              )}
            </Card>
          )
        })}
      </div>

      {submitTarget && (
        <SubmissionModal
          assignment={submitTarget}
          onClose={() => setSubmitTarget(null)}
          onSaved={onRefresh}
        />
      )}
    </div>
  )
}
