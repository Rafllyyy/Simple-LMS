import { useEffect, useState } from 'react'
import Badge from '@/components/Badge'
import Modal from '@/components/Modal'
import Button from '@/components/ui/Button'
import Card from '@/components/ui/Card'
import Input from '@/components/ui/Input'
import Label from '@/components/ui/Label'
import Select from '@/components/ui/Select'
import Textarea from '@/components/ui/Textarea'
import { api } from '@/utils/api'
import { formatDateTime } from '@/utils/format'

function QuestionModal({ quiz, onClose }) {
  const [error, setError] = useState('')
  const [saved, setSaved] = useState(0)
  const [saving, setSaving] = useState(false)

  const handleSubmit = async (event) => {
    event.preventDefault()
    const formEl = event.currentTarget
    setSaving(true)
    setError('')
    const form = new FormData(formEl)
    try {
      await api.addQuestion(quiz.id, {
        text: form.get('text'),
        option_a: form.get('option_a'),
        option_b: form.get('option_b'),
        option_c: form.get('option_c'),
        option_d: form.get('option_d'),
        correct_option: form.get('correct_option'),
        points: Number(form.get('points')),
      })
      formEl.reset()
      setSaved((value) => value + 1)
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  return (
    <Modal title={`Tambah Soal — ${quiz.title}`} onClose={onClose} widthClass="max-w-2xl">
      <form onSubmit={handleSubmit}>
        <div className="space-y-3 px-5 py-4">
          {error && (
            <p role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
              {error}
            </p>
          )}
          {saved > 0 && (
            <p role="status" className="rounded-lg bg-emerald-50 px-3 py-2 text-sm text-emerald-700">
              {saved} soal tersimpan. Tambahkan soal berikutnya atau tutup form.
            </p>
          )}
          <div>
            <Label htmlFor="question-text">Pertanyaan</Label>
            <Textarea id="question-text" name="text" rows={2} required />
          </div>
          <div className="grid gap-2 sm:grid-cols-2">
            <div>
              <Label htmlFor="option-a">Pilihan A</Label>
              <Input id="option-a" name="option_a" required />
            </div>
            <div>
              <Label htmlFor="option-b">Pilihan B</Label>
              <Input id="option-b" name="option_b" required />
            </div>
            <div>
              <Label htmlFor="option-c">Pilihan C (opsional)</Label>
              <Input id="option-c" name="option_c" />
            </div>
            <div>
              <Label htmlFor="option-d">Pilihan D (opsional)</Label>
              <Input id="option-d" name="option_d" />
            </div>
          </div>
          <div className="grid gap-3 sm:grid-cols-2">
            <div>
              <Label htmlFor="correct-option">Jawaban Benar</Label>
              <Select id="correct-option" name="correct_option" defaultValue="A">
                {['A', 'B', 'C', 'D'].map((option) => (
                  <option key={option} value={option}>
                    {option}
                  </option>
                ))}
              </Select>
            </div>
            <div>
              <Label htmlFor="question-points">Poin</Label>
              <Input id="question-points" name="points" type="number" min="1" defaultValue="1" />
            </div>
          </div>
        </div>
        <div className="flex justify-end gap-2 border-t border-gray-200 px-5 py-3">
          <Button variant="secondary" onClick={onClose}>
            Tutup
          </Button>
          <Button type="submit" disabled={saving}>
            {saving ? 'Menyimpan...' : 'Simpan Soal'}
          </Button>
        </div>
      </form>
    </Modal>
  )
}

function AttemptsModal({ quiz, onClose }) {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true
    api
      .quiz(quiz.id)
      .then((result) => {
        if (active) setData(result.quiz)
      })
      .catch((err) => {
        if (active) setError(err.message)
      })
    return () => {
      active = false
    }
  }, [quiz.id])

  return (
    <Modal title={`Hasil — ${quiz.title}`} onClose={onClose} widthClass="max-w-2xl">
      <div className="px-5 py-4">
        {error && <p className="text-sm text-red-700">{error}</p>}
        {!data && !error && <p className="text-sm text-gray-600">Memuat hasil...</p>}
        {data && data.attempts.length === 0 && (
          <p className="text-sm text-gray-600">Belum ada mahasiswa yang mengerjakan kuis ini.</p>
        )}
        {data && data.attempts.length > 0 && (
          <table className="w-full text-left text-sm">
            <thead className="border-b border-gray-200 text-xs text-gray-500 uppercase">
              <tr>
                <th className="py-2">Mahasiswa</th>
                <th className="py-2">Poin</th>
                <th className="py-2">Dikerjakan</th>
              </tr>
            </thead>
            <tbody>
              {data.attempts.map((attempt) => (
                <tr key={attempt.id} className="border-b border-gray-100">
                  <td className="py-2">{attempt.member.user.fullname}</td>
                  <td className="py-2">
                    {attempt.score} / {data.max_score}
                  </td>
                  <td className="py-2 text-gray-600">{formatDateTime(attempt.submitted_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
      <div className="flex justify-end border-t border-gray-200 px-5 py-3">
        <Button variant="secondary" onClick={onClose}>
          Tutup
        </Button>
      </div>
    </Modal>
  )
}

function QuizModal({ quizId, onClose, onSaved }) {
  const [quiz, setQuiz] = useState(null)
  const [answers, setAnswers] = useState({})
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [result, setResult] = useState(null)
  const [remaining, setRemaining] = useState(null)

  useEffect(() => {
    let active = true
    api
      .startQuiz(quizId)
      .then((data) => {
        if (active) {
          setQuiz(data.quiz)
          setRemaining(data.attempt.remaining_seconds)
        }
      })
      .catch((err) => {
        if (active) setError(err.message)
      })
    return () => {
      active = false
    }
  }, [quizId])

  useEffect(() => {
    if (remaining === null || result) return undefined
    if (remaining <= 0) return undefined
    const timer = setInterval(() => {
      setRemaining((value) => (value === null ? null : Math.max(value - 1, 0)))
    }, 1000)
    return () => clearInterval(timer)
  }, [remaining, result])

  const expired = remaining !== null && remaining <= 0

  const handleSubmit = async (event) => {
    event.preventDefault()
    if (expired) {
      setError('Waktu pengerjaan sudah habis.')
      return
    }
    setSubmitting(true)
    setError('')
    try {
      const data = await api.submitQuiz(quizId, answers)
      setResult(data.attempt)
      if (data.attempt.expired) {
        setError('Waktu habis, jawaban tidak dinilai.')
      }
      onSaved()
    } catch (err) {
      setError(err.message)
    } finally {
      setSubmitting(false)
    }
  }

  const minutes = remaining === null ? null : Math.floor(remaining / 60)
  const seconds = remaining === null ? null : remaining % 60

  return (
    <Modal title={quiz?.title || 'Kuis'} onClose={onClose} widthClass="max-w-2xl">
      <form onSubmit={handleSubmit}>
        <div className="space-y-4 px-5 py-4">
          {error && (
            <p role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
              {error}
            </p>
          )}
          {!quiz && !error && <p className="text-sm text-gray-600">Memuat soal...</p>}
          {quiz && (
            <>
              <p className="text-sm text-gray-600">
                {quiz.question_count} soal · {quiz.duration_minutes} menit · nilai maks {quiz.max_score}
              </p>
              {remaining !== null && !result && (
                <p
                  className={`rounded-lg px-3 py-2 text-sm font-semibold ${
                    expired ? 'bg-red-50 text-red-700' : 'bg-amber-50 text-amber-800'
                  }`}
                >
                  {expired
                    ? 'Waktu habis'
                    : `Sisa waktu: ${minutes}:${String(seconds).padStart(2, '0')}`}
                </p>
              )}
              {result ? (
                <div className="rounded-lg border border-emerald-200 bg-emerald-50 p-4">
                  <p className="text-lg font-bold text-emerald-800">
                    Skor: {result.score} / {result.max_score}
                  </p>
                  <p className="text-sm text-emerald-900">
                    {result.correct_count} dari {result.question_count} soal benar.
                  </p>
                </div>
              ) : (
                quiz.questions.map((question, index) => (
                  <fieldset key={question.id} className="rounded-lg border border-gray-200 p-3">
                    <legend className="px-1 text-sm font-semibold text-gray-900">
                      {index + 1}. {question.text}
                    </legend>
                    <div className="mt-2 space-y-1.5">
                      {['A', 'B', 'C', 'D'].map((option) => {
                        const text = question[`option_${option.toLowerCase()}`]
                        if (!text) return null
                        return (
                          <label
                            key={option}
                            className="flex cursor-pointer items-center gap-2 rounded-md px-2 py-1 text-sm text-gray-700 hover:bg-gray-50"
                          >
                            <input
                              type="radio"
                              name={`question-${question.id}`}
                              value={option}
                              checked={answers[question.id] === option}
                              onChange={() =>
                                setAnswers({ ...answers, [question.id]: option })
                              }
                              required
                            />
                            <span>
                              <strong>{option}.</strong> {text}
                            </span>
                          </label>
                        )
                      })}
                    </div>
                  </fieldset>
                ))
              )}
            </>
          )}
        </div>
        <div className="flex justify-end gap-2 border-t border-gray-200 px-5 py-3">
          <Button variant="secondary" onClick={onClose}>
            {result ? 'Tutup' : 'Batal'}
          </Button>
          {quiz && !result && (
            <Button type="submit" disabled={submitting}>
              {submitting ? 'Mengirim...' : 'Kumpulkan Jawaban'}
            </Button>
          )}
        </div>
      </form>
    </Modal>
  )
}

export default function QuizzesTab({ course, canManage, onRefresh }) {
  const [open, setOpen] = useState(false)
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)
  const [questionQuiz, setQuestionQuiz] = useState(null)
  const [attemptsQuiz, setAttemptsQuiz] = useState(null)
  const [takeQuiz, setTakeQuiz] = useState(null)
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
      const data = await api.addQuiz(course.id, {
        title: form.get('title'),
        description: form.get('description'),
        duration_minutes: Number(form.get('duration_minutes')),
        is_published: form.get('is_published') === 'on',
      })
      formEl.reset()
      setOpen(false)
      onRefresh()
      setQuestionQuiz(data.quiz)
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
      await api.updateQuiz(editTarget.id, {
        title: form.get('title'),
        description: form.get('description'),
        duration_minutes: Number(form.get('duration_minutes')),
        is_published: form.get('is_published') === 'on',
      })
      setEditTarget(null)
      onRefresh()
    } catch (err) {
      setEditError(err.message)
    } finally {
      setEditSaving(false)
    }
  }

  const handleDelete = async (quiz) => {
    if (!window.confirm(`Hapus kuis "${quiz.title}" beserta soal dan hasilnya?`)) return
    setError('')
    try {
      await api.deleteQuiz(quiz.id)
      onRefresh()
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <div>
      <div className="flex items-center justify-between gap-3">
        <h2 className="text-base font-semibold text-gray-900">Kuis</h2>
        {canManage && (
          <Button size="sm" onClick={() => setOpen((value) => !value)}>
            {open ? 'Tutup Form' : '+ Buat Kuis'}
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
                <Label htmlFor="quiz-title">Judul Kuis</Label>
                <Input id="quiz-title" name="title" required />
              </div>
              <div>
                <Label htmlFor="quiz-duration">Durasi (menit)</Label>
                <Input id="quiz-duration" name="duration_minutes" type="number" min="1" defaultValue="15" />
              </div>
            </div>
            <div>
              <Label htmlFor="quiz-description">Deskripsi</Label>
              <Textarea id="quiz-description" name="description" rows={2} />
            </div>
            <label className="flex items-center gap-2 text-sm text-gray-700">
              <input type="checkbox" name="is_published" /> Langsung publikasikan
            </label>
            <Button type="submit" size="sm" disabled={saving}>
              {saving ? 'Menyimpan...' : 'Simpan Kuis'}
            </Button>
          </form>
        </Card>
      )}

      {editTarget && canManage && (
        <Card className="mt-3 p-4">
          <form onSubmit={handleUpdate} className="space-y-3">
            <p className="text-sm font-semibold text-gray-700">Edit Kuis</p>
            {editError && (
              <p role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
                {editError}
              </p>
            )}
            <div className="grid gap-3 sm:grid-cols-2">
              <div>
                <Label htmlFor="edit-quiz-title">Judul Kuis</Label>
                <Input id="edit-quiz-title" name="title" defaultValue={editTarget.title} required />
              </div>
              <div>
                <Label htmlFor="edit-quiz-duration">Durasi (menit)</Label>
                <Input
                  id="edit-quiz-duration"
                  name="duration_minutes"
                  type="number"
                  min="1"
                  defaultValue={editTarget.duration_minutes}
                />
              </div>
            </div>
            <div>
              <Label htmlFor="edit-quiz-description">Deskripsi</Label>
              <Textarea
                id="edit-quiz-description"
                name="description"
                rows={2}
                defaultValue={editTarget.description}
              />
            </div>
            <label className="flex items-center gap-2 text-sm text-gray-700">
              <input
                type="checkbox"
                name="is_published"
                defaultChecked={editTarget.is_published}
              />{' '}
              Publikasikan
            </label>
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
        {course.quizzes.length === 0 && (
          <p className="text-sm text-gray-600">Belum ada kuis.</p>
        )}
        {course.quizzes.map((quiz) => {
          const attempt = quiz.my_attempt
          const attemptPercent =
            attempt && quiz.max_score
              ? Math.round((attempt.score / quiz.max_score) * 100)
              : null

          return (
            <Card key={quiz.id} className="p-4">
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <h3 className="font-semibold text-gray-900">{quiz.title}</h3>
                  <p className="mt-0.5 text-xs text-gray-500">
                    {quiz.question_count} soal · {quiz.duration_minutes} menit · nilai maks{' '}
                    {quiz.max_score}
                  </p>
                </div>
                <Badge tone={quiz.is_published ? 'success' : 'warning'}>
                  {quiz.is_published ? 'Dipublikasikan' : 'Draf'}
                </Badge>
              </div>

              {quiz.description && (
                <p className="mt-2 text-sm text-gray-700">{quiz.description}</p>
              )}

              {canManage ? (
                <div className="mt-3 flex flex-wrap items-center gap-2">
                  <Badge tone="neutral">{quiz.attempt_count} pengerjaan</Badge>
                  <Button size="sm" variant="secondary" onClick={() => setQuestionQuiz(quiz)}>
                    + Tambah Soal
                  </Button>
                  <Button size="sm" variant="secondary" onClick={() => setAttemptsQuiz(quiz)}>
                    Lihat Hasil
                  </Button>
                  <Button size="sm" variant="secondary" onClick={() => setEditTarget(quiz)}>
                    Edit
                  </Button>
                  <Button size="sm" variant="danger" onClick={() => handleDelete(quiz)}>
                    Hapus
                  </Button>
                </div>
              ) : attempt ? (
                <div className="mt-3 rounded-lg border border-emerald-200 bg-emerald-50 p-3 text-sm text-emerald-900">
                  Sudah dikerjakan {formatDateTime(attempt.submitted_at)} · Skor{' '}
                  <strong>{attempt.score}</strong> / {quiz.max_score}
                  {attemptPercent !== null && ` (${attemptPercent}%)`}
                </div>
              ) : (
                <Button size="sm" className="mt-3" onClick={() => setTakeQuiz(quiz.id)}>
                  Kerjakan Kuis
                </Button>
              )}
            </Card>
          )
        })}
      </div>

      {questionQuiz && (
        <QuestionModal
          quiz={questionQuiz}
          onClose={() => {
            setQuestionQuiz(null)
            onRefresh()
          }}
        />
      )}
      {attemptsQuiz && (
        <AttemptsModal quiz={attemptsQuiz} onClose={() => setAttemptsQuiz(null)} />
      )}
      {takeQuiz && (
        <QuizModal quizId={takeQuiz} onClose={() => setTakeQuiz(null)} onSaved={onRefresh} />
      )}
    </div>
  )
}
