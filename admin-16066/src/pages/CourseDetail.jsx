import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams, useSearchParams } from 'react-router-dom'
import Badge, { RoleBadge } from '@/components/Badge'
import AnnouncementsTab from '@/components/course/AnnouncementsTab'
import AssignmentsTab from '@/components/course/AssignmentsTab'
import AttendanceTab from '@/components/course/AttendanceTab'
import ContentsTab from '@/components/course/ContentsTab'
import ForumTab from '@/components/course/ForumTab'
import GradesTab from '@/components/course/GradesTab'
import ParticipantsTab from '@/components/course/ParticipantsTab'
import QuizzesTab from '@/components/course/QuizzesTab'
import Modal from '@/components/Modal'
import Button from '@/components/ui/Button'
import Card from '@/components/ui/Card'
import Input from '@/components/ui/Input'
import Label from '@/components/ui/Label'
import Select from '@/components/ui/Select'
import Textarea from '@/components/ui/Textarea'
import { api } from '@/utils/api'

const TABS = [
  { key: 'ringkasan', label: 'Ringkasan' },
  { key: 'materi', label: 'Materi' },
  { key: 'tugas', label: 'Tugas' },
  { key: 'kuis', label: 'Kuis' },
  { key: 'forum', label: 'Forum' },
  { key: 'nilai', label: 'Nilai' },
  { key: 'presensi', label: 'Presensi' },
  { key: 'peserta', label: 'Peserta' },
]

export default function CourseDetail() {
  const { courseId } = useParams()
  const navigate = useNavigate()
  const [searchParams, setSearchParams] = useSearchParams()
  const [course, setCourse] = useState(null)
  const [error, setError] = useState('')
  const requestedTab = searchParams.get('tab')
  const tab = TABS.some((item) => item.key === requestedTab)
    ? requestedTab
    : 'ringkasan'
  const selectTab = (key) => {
    const next = new URLSearchParams(searchParams)
    if (key === 'ringkasan') next.delete('tab')
    else next.set('tab', key)
    setSearchParams(next, { replace: true })
  }
  const [editOpen, setEditOpen] = useState(false)
  const [lecturers, setLecturers] = useState([])
  const [formError, setFormError] = useState('')
  const [saving, setSaving] = useState(false)
  const [notice, setNotice] = useState('')

  const load = () => {
    setError('')
    api
      .course(courseId)
      .then((data) => setCourse(data.course))
      .catch((err) => setError(err.message))
  }

  useEffect(() => {
    let active = true
    api
      .course(courseId)
      .then((data) => {
        if (active) setCourse(data.course)
      })
      .catch((err) => {
        if (active) setError(err.message)
      })
    return () => {
      active = false
    }
  }, [courseId])

  const openEdit = () => {
    setEditOpen(true)
    setFormError('')
    if (lecturers.length === 0) {
      api
        .lecturers()
        .then((data) => setLecturers(data.users))
        .catch((err) => setFormError(err.message))
    }
  }

  const handleEdit = async (event) => {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    setSaving(true)
    setFormError('')
    try {
      await api.updateCourse(courseId, {
        code: (form.get('code') || '').trim().toUpperCase(),
        name: (form.get('name') || '').trim(),
        description: (form.get('description') || '').trim(),
        teacher_id: Number(form.get('teacher_id')),
        is_active: form.get('is_active') === 'on',
      })
      setEditOpen(false)
      setNotice('Mata kuliah berhasil diperbarui.')
      load()
    } catch (err) {
      setFormError(err.message)
    } finally {
      setSaving(false)
    }
  }

  const handleDelete = async () => {
    if (
      !window.confirm(
        `Hapus mata kuliah "${course.name}"? Semua materi, tugas, kuis, dan forum ikut terhapus.`,
      )
    ) {
      return
    }
    try {
      await api.deleteCourse(courseId)
      navigate('/admin/courses', { replace: true })
    } catch (err) {
      setError(err.message)
    }
  }

  const handleLeave = async () => {
    if (!window.confirm(`Keluar dari mata kuliah "${course.name}"?`)) return
    try {
      await api.leaveCourse(courseId)
      navigate('/admin/courses', { replace: true })
    } catch (err) {
      setError(err.message)
    }
  }

  const handleRegenerate = async () => {
    if (!window.confirm('Ganti kode mata kuliah? Kode lama tidak berlaku lagi.')) return
    try {
      const data = await api.regenerateCode(courseId)
      setNotice(`Kode baru: ${data.code}`)
      load()
    } catch (err) {
      setError(err.message)
    }
  }

  if (error) {
    return (
      <div role="alert" className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
        {error}{' '}
        <button type="button" onClick={load} className="font-semibold underline">
          Coba lagi
        </button>
      </div>
    )
  }

  if (!course) {
    return <p className="text-sm text-gray-600">Memuat mata kuliah...</p>
  }

  const canManage = course.role === 'dosen' || course.role === 'admin'
  const isMahasiswa = course.role === 'mahasiswa'

  return (
    <>
      <Link to="/admin/courses" className="text-sm text-sky-700 hover:underline">
        ← Semua mata kuliah
      </Link>

      {notice && (
        <p role="status" className="mt-3 rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm text-emerald-700">
          {notice}
        </p>
      )}

      <Card className="mt-3 p-5 shadow-sm">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div className="min-w-0">
            <div className="flex flex-wrap items-center gap-2">
              {course.code && <Badge tone="dosen">{course.code}</Badge>}
              <RoleBadge role={course.role} />
              {isMahasiswa && <Badge tone="neutral">Peserta</Badge>}
            </div>
            <h1 className="mt-2 text-xl font-bold break-words text-gray-900">{course.name}</h1>
            <p className="mt-1 text-sm text-gray-600">
              Dosen pengampu: <span className="font-medium text-gray-800">{course.teacher.fullname}</span>
            </p>
          </div>
          <div className="flex flex-wrap items-center justify-end gap-2 text-right text-xs text-gray-500">
            <div>
              <p>{course.member_count} anggota</p>
              <p>{course.content_count} materi</p>
            </div>
            {course.role === 'admin' && (
              <div className="flex gap-2">
                <Button size="sm" variant="secondary" onClick={openEdit}>
                  Edit
                </Button>
                <Button size="sm" variant="danger" onClick={handleDelete}>
                  Hapus
                </Button>
              </div>
            )}
            {canManage && (
              <Button size="sm" variant="secondary" onClick={handleRegenerate}>
                Ganti Kode
              </Button>
            )}
            {isMahasiswa && (
              <Button size="sm" variant="secondary" onClick={handleLeave}>
                Keluar Kelas
              </Button>
            )}
          </div>
        </div>

        <p className="mt-3 text-sm whitespace-pre-line text-gray-700">{course.description}</p>

        <div className="mt-4 grid grid-cols-2 gap-2 sm:grid-cols-4">
          {[
            { label: 'Materi', value: course.content_count },
            { label: 'Tugas', value: course.assignment_count },
            { label: 'Kuis', value: course.quiz_count },
            { label: 'Pengumuman', value: course.announcement_count },
          ].map((item) => (
            <div key={item.label} className="rounded-lg bg-gray-50 px-3 py-2 text-center">
              <p className="text-lg font-bold text-gray-900">{item.value}</p>
              <p className="text-xs text-gray-600">{item.label}</p>
            </div>
          ))}
        </div>
      </Card>

      <div className="mt-5 flex gap-1 overflow-x-auto border-b border-gray-200 pb-px">
        {TABS.map((item) => (
          <button
            key={item.key}
            type="button"
            onClick={() => selectTab(item.key)}
            className={`min-h-10 shrink-0 rounded-t-lg px-3 text-sm font-medium transition-colors ${
              tab === item.key
                ? 'border-b-2 border-sky-700 bg-white text-sky-700'
                : 'text-gray-600 hover:bg-gray-100'
            }`}
          >
            {item.label}
          </button>
        ))}
      </div>

      <div className="mt-4">
        {tab === 'ringkasan' && (
          <AnnouncementsTab course={course} canManage={canManage} onRefresh={load} />
        )}
        {tab === 'materi' && (
          <ContentsTab course={course} canManage={canManage} onRefresh={load} />
        )}
        {tab === 'tugas' && (
          <AssignmentsTab course={course} canManage={canManage} onRefresh={load} />
        )}
        {tab === 'kuis' && (
          <QuizzesTab course={course} canManage={canManage} onRefresh={load} />
        )}
        {tab === 'forum' && (
          <ForumTab course={course} canManage={canManage} onRefresh={load} />
        )}
        {tab === 'nilai' && <GradesTab course={course} role={course.role} />}
        {tab === 'presensi' && (
          <AttendanceTab course={course} canManage={canManage} />
        )}
        {tab === 'peserta' && (
          <ParticipantsTab course={course} canManage={canManage} onRefresh={load} />
        )}
      </div>

      {editOpen && (
        <Modal title="Edit Mata Kuliah" onClose={() => setEditOpen(false)} widthClass="max-w-lg">
          <form onSubmit={handleEdit}>
            <div className="space-y-3 px-5 py-4">
              {formError && (
                <p role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
                  {formError}
                </p>
              )}
              <div className="grid gap-3 sm:grid-cols-2">
                <div>
                  <Label htmlFor="edit-course-code">Kode Mata Kuliah</Label>
                  <Input
                    id="edit-course-code"
                    name="code"
                    defaultValue={course.code}
                    onInput={(event) => {
                      event.target.value = event.target.value.toUpperCase()
                    }}
                    required
                  />
                </div>
                <div>
                  <Label htmlFor="edit-course-name">Nama Mata Kuliah</Label>
                  <Input id="edit-course-name" name="name" defaultValue={course.name} required />
                </div>
              </div>
              <div>
                <Label htmlFor="edit-course-teacher">Dosen Pengampu</Label>
                <Select
                  id="edit-course-teacher"
                  name="teacher_id"
                  defaultValue={course.teacher.id}
                  required
                >
                  {lecturers.map((lecturer) => (
                    <option key={lecturer.id} value={lecturer.id}>
                      {lecturer.fullname} ({lecturer.username})
                    </option>
                  ))}
                  {!lecturers.some((lecturer) => lecturer.id === course.teacher.id) && (
                    <option value={course.teacher.id}>{course.teacher.fullname}</option>
                  )}
                </Select>
              </div>
              <div>
                <Label htmlFor="edit-course-description">Deskripsi</Label>
                <Textarea
                  id="edit-course-description"
                  name="description"
                  rows={3}
                  defaultValue={course.description}
                />
              </div>
              <label className="flex items-center gap-2 text-sm text-gray-700">
                <input type="checkbox" name="is_active" defaultChecked /> Aktif dan tampil di daftar
              </label>
            </div>
            <div className="flex justify-end gap-2 border-t border-gray-200 px-5 py-3">
              <Button variant="secondary" onClick={() => setEditOpen(false)}>
                Batal
              </Button>
              <Button type="submit" disabled={saving}>
                {saving ? 'Menyimpan...' : 'Simpan Perubahan'}
              </Button>
            </div>
          </form>
        </Modal>
      )}
    </>
  )
}
