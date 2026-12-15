import { useEffect, useState } from 'react'
import Modal from '@/components/Modal'
import CourseCard from '@/components/CourseCard'
import Badge from '@/components/Badge'
import Button from '@/components/ui/Button'
import Input from '@/components/ui/Input'
import Label from '@/components/ui/Label'
import Select from '@/components/ui/Select'
import Textarea from '@/components/ui/Textarea'
import { api } from '@/utils/api'
import { getUser } from '@/utils/session'

export default function Courses() {
  const [courses, setCourses] = useState(null)
  const [error, setError] = useState('')
  const [version, setVersion] = useState(0)
  const [joinOpen, setJoinOpen] = useState(false)
  const [code, setCode] = useState('')
  const [joinError, setJoinError] = useState('')
  const [joinMessage, setJoinMessage] = useState('')
  const [joining, setJoining] = useState(false)
  const [createOpen, setCreateOpen] = useState(false)
  const [lecturers, setLecturers] = useState(null)
  const [lecturerError, setLecturerError] = useState('')
  const [createError, setCreateError] = useState('')
  const [createMessage, setCreateMessage] = useState('')
  const [creating, setCreating] = useState(false)
  const [search, setSearch] = useState('')
  const [query, setQuery] = useState('')
  const user = getUser()

  const load = () => {
    setError('')
    setVersion((current) => current + 1)
  }

  useEffect(() => {
    let active = true
    const params = query ? `?q=${encodeURIComponent(query)}` : ''
    api
      .courses(params)
      .then((data) => {
        if (active) setCourses(data.courses)
      })
      .catch((err) => {
        if (active) setError(err.message)
      })
    return () => {
      active = false
    }
  }, [version, query])

  const handleJoin = async (event) => {
    event.preventDefault()
    setJoining(true)
    setJoinError('')
    try {
      const result = await api.joinCourse(code)
      setJoinMessage(result.detail)
      setCode('')
      load()
    } catch (err) {
      setJoinError(err.message)
    } finally {
      setJoining(false)
    }
  }

  const openCreate = () => {
    setCreateOpen(true)
    setCreateError('')
    setCreateMessage('')
    setLecturerError('')
    if (lecturers !== null) return
    api
      .lecturers()
      .then((data) => setLecturers(data.users))
      .catch((err) => setLecturerError(err.message))
  }

  const handleCreate = async (event) => {
    event.preventDefault()
    const formEl = event.currentTarget
    const form = new FormData(formEl)
    setCreating(true)
    setCreateError('')
    try {
      const data = await api.createCourse({
        code: (form.get('code') || '').trim().toUpperCase(),
        name: (form.get('name') || '').trim(),
        description: (form.get('description') || '').trim(),
        teacher_id: Number(form.get('teacher_id')),
        is_active: form.get('is_active') === 'on',
      })
      setCreateMessage(`Mata kuliah ${data.course.name} berhasil dibuat.`)
      formEl.reset()
      setCreateOpen(false)
      load()
    } catch (err) {
      setCreateError(err.message)
    } finally {
      setCreating(false)
    }
  }

  return (
    <>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-gray-900">Mata Kuliah</h1>
          <p className="mt-1 text-sm text-gray-600">
            {user?.role === 'mahasiswa'
              ? 'Mata kuliah yang kamu ikuti.'
              : user?.role === 'dosen'
                ? 'Mata kuliah yang kamu ampu.'
                : 'Semua mata kuliah di LMS.'}
          </p>
        </div>
        {user?.role === 'mahasiswa' && (
          <Button onClick={() => { setJoinOpen(true); setJoinMessage(''); setJoinError('') }}>
            + Gabung Mata Kuliah
          </Button>
        )}
        {user?.role === 'admin' && (
          <Button onClick={openCreate}>+ Tambah Mata Kuliah</Button>
        )}
      </div>

      <form
        onSubmit={(event) => {
          event.preventDefault()
          setQuery(search.trim())
        }}
        className="mt-4 flex flex-wrap gap-2"
      >
        <Input
          aria-label="Cari mata kuliah"
          placeholder="Cari kode atau nama mata kuliah..."
          value={search}
          onChange={(event) => setSearch(event.target.value)}
          className="max-w-sm flex-1"
        />
        <Button type="submit" variant="secondary">
          Cari
        </Button>
        {query && (
          <Button
            type="button"
            variant="secondary"
            onClick={() => {
              setSearch('')
              setQuery('')
            }}
          >
            Reset
          </Button>
        )}
      </form>

      {createMessage && (
        <p role="status" className="mt-4 rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm text-emerald-700">
          {createMessage}
        </p>
      )}

      {error && (
        <div role="alert" className="mt-4 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          {error}{' '}
          <button type="button" onClick={load} className="font-semibold underline">
            Coba lagi
          </button>
        </div>
      )}

      {!courses && !error && <p className="mt-4 text-sm text-gray-600">Memuat mata kuliah...</p>}

      {courses && courses.length === 0 && (
        <p className="mt-4 text-sm text-gray-600">
          Belum ada mata kuliah. {user?.role === 'mahasiswa' && 'Klik "Gabung Mata Kuliah" untuk masuk memakai kode.'}
        </p>
      )}

      {courses && courses.length > 0 && (
        <div className="mt-4 grid gap-4 sm:grid-cols-2">
          {courses.map((course) => (
            <CourseCard key={course.id} course={course} />
          ))}
        </div>
      )}

      {joinOpen && (
        <Modal title="Gabung Mata Kuliah" onClose={() => setJoinOpen(false)}>
          <form onSubmit={handleJoin}>
            <div className="space-y-3 px-5 py-4">
              <p className="text-sm text-gray-600">
                Masukkan kode mata kuliah dari dosen, misalnya <Badge tone="dosen">PSS01</Badge>.
              </p>
              {joinError && (
                <p role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
                  {joinError}
                </p>
              )}
              {joinMessage && (
                <p role="status" className="rounded-lg bg-emerald-50 px-3 py-2 text-sm text-emerald-700">
                  {joinMessage}
                </p>
              )}
              <div>
                <Label htmlFor="course-code">Kode Mata Kuliah</Label>
                <Input
                  id="course-code"
                  value={code}
                  onChange={(event) => setCode(event.target.value.toUpperCase())}
                  placeholder="Contoh: PSS01"
                  required
                />
              </div>
            </div>
            <div className="flex justify-end gap-2 border-t border-gray-200 px-5 py-3">
              <Button variant="secondary" onClick={() => setJoinOpen(false)}>
                Tutup
              </Button>
              <Button type="submit" disabled={joining}>
                {joining ? 'Memproses...' : 'Gabung'}
              </Button>
            </div>
          </form>
        </Modal>
      )}
      {createOpen && (
        <Modal title="Tambah Mata Kuliah" onClose={() => setCreateOpen(false)} widthClass="max-w-lg">
          <form onSubmit={handleCreate}>
            <div className="space-y-3 px-5 py-4">
              {createError && (
                <p role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
                  {createError}
                </p>
              )}
              {lecturerError && (
                <p role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
                  {lecturerError}
                </p>
              )}
              <div className="grid gap-3 sm:grid-cols-2">
                <div>
                  <Label htmlFor="new-course-code">Kode Mata Kuliah</Label>
                  <Input
                    id="new-course-code"
                    name="code"
                    placeholder="Contoh: PSS02"
                    onInput={(event) => {
                      event.target.value = event.target.value.toUpperCase()
                    }}
                    required
                  />
                </div>
                <div>
                  <Label htmlFor="new-course-name">Nama Mata Kuliah</Label>
                  <Input id="new-course-name" name="name" placeholder="Contoh: Pemrograman Mobile" required />
                </div>
              </div>
              <div>
                <Label htmlFor="new-course-teacher">Dosen Pengampu</Label>
                <Select id="new-course-teacher" name="teacher_id" defaultValue="" required>
                  <option value="" disabled>
                    Pilih dosen
                  </option>
                  {(lecturers || []).map((lecturer) => (
                    <option key={lecturer.id} value={lecturer.id}>
                      {lecturer.fullname} ({lecturer.username})
                    </option>
                  ))}
                </Select>
                {lecturers === null && !lecturerError && (
                  <p className="mt-1 text-xs text-gray-500">Memuat daftar dosen...</p>
                )}
                {lecturers && lecturers.length === 0 && (
                  <p className="mt-1 text-xs text-red-700">Belum ada pengguna dengan role dosen.</p>
                )}
              </div>
              <div>
                <Label htmlFor="new-course-description">Deskripsi</Label>
                <Textarea
                  id="new-course-description"
                  name="description"
                  rows={3}
                  placeholder="Ringkasan isi mata kuliah..."
                />
              </div>
              <label className="flex items-center gap-2 text-sm text-gray-700">
                <input type="checkbox" name="is_active" defaultChecked /> Aktif dan tampil di daftar
              </label>
            </div>
            <div className="flex justify-end gap-2 border-t border-gray-200 px-5 py-3">
              <Button variant="secondary" onClick={() => setCreateOpen(false)}>
                Batal
              </Button>
              <Button type="submit" disabled={creating || !lecturers?.length}>
                {creating ? 'Menyimpan...' : 'Simpan Mata Kuliah'}
              </Button>
            </div>
          </form>
        </Modal>
      )}
    </>
  )
}
