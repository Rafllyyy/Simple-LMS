import { useEffect, useState } from 'react'
import Badge from '@/components/Badge'
import Button from '@/components/ui/Button'
import Card from '@/components/ui/Card'
import Input from '@/components/ui/Input'
import Label from '@/components/ui/Label'
import Select from '@/components/ui/Select'
import { api } from '@/utils/api'
import { formatDate } from '@/utils/format'

const STATUS_OPTIONS = [
  { value: 'present', label: 'Hadir' },
  { value: 'permitted', label: 'Izin' },
  { value: 'sick', label: 'Sakit' },
  { value: 'absent', label: 'Alfa' },
]

const SELF_STATUS_OPTIONS = STATUS_OPTIONS.filter((item) => item.value !== 'absent')

const STATUS_TONES = {
  present: 'success',
  permitted: 'dosen',
  sick: 'warning',
  absent: 'danger',
}

const COUNT_ORDER = ['present', 'permitted', 'sick', 'absent']

const DEFAULT_FORM = {
  title: '',
  date: '',
  start_time: '08:00',
  end_time: '09:40',
}

function todayInputValue() {
  const now = new Date()
  const pad = (value) => String(value).padStart(2, '0')
  return `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`
}

function buildDraft(session) {
  const draft = {}
  for (const record of session.records || []) {
    draft[record.member_id] = {
      status: record.status,
      note: record.note || '',
    }
  }
  return draft
}

function StatusBadge({ status, label }) {
  return (
    <Badge tone={STATUS_TONES[status] || 'neutral'}>
      {label || STATUS_OPTIONS.find((item) => item.value === status)?.label || status}
    </Badge>
  )
}

function OpenBadge({ phase }) {
  const meta = PHASE_META[phase] || PHASE_META.closed
  return <Badge tone={meta.tone}>{meta.label}</Badge>
}

const PHASE_META = {
  open: { label: 'Presensi Dibuka', tone: 'success' },
  upcoming: { label: 'Belum Waktunya', tone: 'warning' },
  closed: { label: 'Presensi Ditutup', tone: 'neutral' },
  ended: { label: 'Waktu Presensi Habis', tone: 'danger' },
}

function sessionPhase(session) {
  if (session.phase) return session.phase
  return session.is_open ? 'open' : 'closed'
}

function CountBadges({ counts, total }) {
  return (
    <div className="flex flex-wrap items-center gap-1.5">
      {COUNT_ORDER.map((key) => (
        <Badge key={key} tone={STATUS_TONES[key]}>
          {STATUS_OPTIONS.find((item) => item.value === key)?.label}: {counts?.[key] || 0}
        </Badge>
      ))}
      <span className="text-xs text-gray-500">{total} mahasiswa</span>
    </div>
  )
}

function StudentSessionCard({ session, onCheckedIn }) {
  const [status, setStatus] = useState(
    session.my_status === 'absent' || !session.my_status ? 'present' : session.my_status,
  )
  const [note, setNote] = useState(session.my_note || '')
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const phase = sessionPhase(session)

  const handleCheckIn = async (event) => {
    event.preventDefault()
    setSaving(true)
    setError('')
    try {
      const result = await api.checkInAttendance(session.id, { status, note })
      onCheckedIn(result)
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  return (
    <Card className="p-4">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="min-w-0">
          <h3 className="font-semibold break-words text-gray-900">{session.title}</h3>
          <p className="mt-0.5 text-xs text-gray-500">
            {formatDate(session.date)} · {session.start_time}–{session.end_time}
          </p>
          <div className="mt-2 flex flex-wrap items-center gap-2">
            <StatusBadge status={session.my_status} label={session.my_status_label} />
            <OpenBadge phase={phase} />
            {session.my_note && (
              <span className="text-xs text-gray-600">Catatan: {session.my_note}</span>
            )}
          </div>
        </div>
      </div>

      {phase === 'open' ? (
        <form onSubmit={handleCheckIn} className="mt-4 border-t border-gray-200 pt-4">
          <p className="text-sm font-medium text-gray-700">Presensi Saya</p>
          {error && (
            <p role="alert" className="mt-2 rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
              {error}
            </p>
          )}
          <div className="mt-3 grid gap-3 sm:grid-cols-[10rem_1fr_auto] sm:items-end">
            <div>
              <Label htmlFor={`attendance-status-${session.id}`}>Status Kehadiran</Label>
              <Select
                id={`attendance-status-${session.id}`}
                value={status}
                onChange={(event) => setStatus(event.target.value)}
              >
                {SELF_STATUS_OPTIONS.map((option) => (
                  <option key={option.value} value={option.value}>
                    {option.label}
                  </option>
                ))}
              </Select>
            </div>
            <div>
              <Label htmlFor={`attendance-note-${session.id}`}>Catatan (opsional)</Label>
              <Input
                id={`attendance-note-${session.id}`}
                value={note}
                onChange={(event) => setNote(event.target.value)}
                maxLength={200}
                placeholder="contoh: izin kegiatan kampus"
              />
            </div>
            <Button type="submit" size="sm" disabled={saving}>
              {saving
                ? 'Mengirim...'
                : session.my_status === 'absent' || !session.my_status
                  ? 'Kirim Presensi'
                  : 'Perbarui Presensi'}
            </Button>
          </div>
        </form>
      ) : phase === 'upcoming' ? (
        <p className="mt-3 text-xs text-gray-600">
          Presensi belum waktunya. Jadwal presensi dimulai {formatDate(session.date)} pukul{' '}
          {session.start_time}.
        </p>
      ) : phase === 'ended' ? (
        <p className="mt-3 text-xs text-gray-600">
          Presensi sudah ditutup karena melewati jam selesai ({session.end_time}).
        </p>
      ) : (
        <p className="mt-3 text-xs text-gray-600">
          Presensi ditutup oleh dosen. Status Alfa diisi otomatis bila tidak melakukan presensi.
        </p>
      )}
    </Card>
  )
}

export default function AttendanceTab({ course, canManage }) {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')

  const [formOpen, setFormOpen] = useState(false)
  const [editingSession, setEditingSession] = useState(null)
  const [form, setForm] = useState(() => ({ ...DEFAULT_FORM, date: todayInputValue() }))
  const [savingSession, setSavingSession] = useState(false)
  const [deletingId, setDeletingId] = useState(null)
  const [togglingId, setTogglingId] = useState(null)

  const [panelSessionId, setPanelSessionId] = useState(null)
  const [panel, setPanel] = useState(null)
  const [draft, setDraft] = useState({})
  const [panelLoading, setPanelLoading] = useState(false)
  const [savingRecords, setSavingRecords] = useState(false)

  const load = () => {
    setError('')
    api
      .attendance(course.id)
      .then(setData)
      .catch((err) => setError(err.message))
  }

  useEffect(() => {
    let active = true
    api
      .attendance(course.id)
      .then((result) => {
        if (active) setData(result)
      })
      .catch((err) => {
        if (active) setError(err.message)
      })
    return () => {
      active = false
    }
  }, [course.id])

  const resetForm = () => {
    setEditingSession(null)
    setForm({ ...DEFAULT_FORM, date: todayInputValue() })
  }

  const openCreate = () => {
    resetForm()
    setError('')
    setNotice('')
    setFormOpen(true)
  }

  const openEdit = (session) => {
    setEditingSession(session)
    setForm({
      title: session.title,
      date: session.date,
      start_time: session.start_time || '08:00',
      end_time: session.end_time || '09:40',
    })
    setError('')
    setNotice('')
    setFormOpen(true)
  }

  const patchSessionInData = (updated) => {
    setData((current) =>
      current
        ? {
            ...current,
            sessions: (current.sessions || []).map((row) =>
              row.id === updated.id ? { ...row, ...updated } : row,
            ),
          }
        : current,
    )
  }

  const handleSaveSession = async (event) => {
    event.preventDefault()
    setSavingSession(true)
    setError('')
    setNotice('')
    try {
      if (editingSession) {
        const result = await api.updateAttendanceSession(editingSession.id, form)
        patchSessionInData(result.session)
        setPanel((current) =>
          current && current.id === result.session.id
            ? {
                ...current,
                title: result.session.title,
                date: result.session.date,
                start_time: result.session.start_time,
                end_time: result.session.end_time,
                is_open: result.session.is_open,
                phase: result.session.phase,
                can_check_in: result.session.can_check_in,
              }
            : current,
        )
        setNotice('Sesi presensi berhasil diperbarui.')
      } else {
        await api.addAttendanceSession(course.id, form)
        setNotice('Sesi presensi berhasil dibuat.')
      }
      setFormOpen(false)
      resetForm()
      load()
    } catch (err) {
      setError(err.message)
    } finally {
      setSavingSession(false)
    }
  }

  const handleToggleOpen = async (session) => {
    setTogglingId(session.id)
    setError('')
    setNotice('')
    try {
      const result = await api.updateAttendanceSession(session.id, {
        is_open: !session.is_open,
      })
      patchSessionInData(result.session)
      if (panel && panel.id === session.id) {
        setPanel(result.session)
        setDraft(buildDraft(result.session))
      }
      if (result.session.is_open) {
        setNotice(
          result.session.phase === 'upcoming'
            ? 'Presensi dibuka. Mahasiswa bisa melakukan presensi saat jam mulai tiba.'
            : 'Presensi dibuka. Mahasiswa sekarang bisa melakukan presensi.',
        )
      } else {
        setNotice(
          result.session.phase === 'ended'
            ? 'Presensi sudah lewat waktu dan ditutup otomatis.'
            : 'Presensi ditutup.',
        )
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setTogglingId(null)
    }
  }

  const handleCheckedIn = (result) => {
    setData((current) =>
      current
        ? {
            ...current,
            summary: result.summary || current.summary,
            sessions: (current.sessions || []).map((row) =>
              row.id === result.session.id ? { ...row, ...result.session } : row,
            ),
          }
        : current,
    )
    setError('')
    setNotice('Presensi kamu berhasil disimpan.')
  }

  const handleDeleteSession = async (session) => {
    if (
      !window.confirm(
        `Hapus sesi presensi "${session.title}"? Semua status kehadiran pada sesi ini ikut terhapus.`,
      )
    ) {
      return
    }
    setDeletingId(session.id)
    setError('')
    setNotice('')
    try {
      await api.deleteAttendanceSession(session.id)
      if (panelSessionId === session.id) {
        setPanelSessionId(null)
        setPanel(null)
        setDraft({})
      }
      if (editingSession?.id === session.id) {
        setFormOpen(false)
        resetForm()
      }
      setNotice('Sesi presensi berhasil dihapus.')
      load()
    } catch (err) {
      setError(err.message)
    } finally {
      setDeletingId(null)
    }
  }

  const openPanel = async (session) => {
    setPanelSessionId(session.id)
    setPanel(null)
    setDraft({})
    setPanelLoading(true)
    setError('')
    setNotice('')
    try {
      const result = await api.attendanceDetail(session.id)
      setPanel(result.session)
      setDraft(buildDraft(result.session))
    } catch (err) {
      setError(err.message)
    } finally {
      setPanelLoading(false)
    }
  }

  const closePanel = () => {
    setPanelSessionId(null)
    setPanel(null)
    setDraft({})
  }

  const updateDraft = (memberId, field, value) => {
    setDraft((current) => ({
      ...current,
      [memberId]: {
        status: current[memberId]?.status || 'absent',
        note: current[memberId]?.note || '',
        [field]: value,
      },
    }))
  }

  const markAllPresent = () => {
    setDraft((current) => {
      const next = {}
      for (const [memberId, item] of Object.entries(current)) {
        next[memberId] = { ...item, status: 'present' }
      }
      return next
    })
  }

  const handleSaveRecords = async () => {
    if (!panel) return
    setSavingRecords(true)
    setError('')
    setNotice('')
    try {
      const records = (panel.records || []).map((record) => ({
        member_id: record.member_id,
        status: draft[record.member_id]?.status || 'absent',
        note: draft[record.member_id]?.note || '',
      }))
      const result = await api.saveAttendanceRecords(panel.id, records)
      setPanel(result.session)
      setDraft(buildDraft(result.session))
      patchSessionInData(result.session)
      setNotice('Presensi berhasil disimpan.')
      load()
    } catch (err) {
      setError(err.message)
    } finally {
      setSavingRecords(false)
    }
  }

  if (error && !data) {
    return (
      <div role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
        {error}{' '}
        <button type="button" onClick={load} className="font-semibold underline">
          Coba lagi
        </button>
      </div>
    )
  }
  if (!data) {
    return <p className="text-sm text-gray-600">Memuat presensi...</p>
  }

  const summary = data.summary
  const sessions = data.sessions || []

  return (
    <div>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-base font-semibold text-gray-900">Presensi Perkuliahan</h2>
          <p className="text-sm text-gray-600">
            {canManage
              ? 'Buka atau tutup presensi dan kelola kehadiran mahasiswa untuk setiap pertemuan.'
              : 'Lakukan presensi sendiri saat dosen membuka sesi presensi.'}
          </p>
        </div>
        {canManage && (
          <Button
            size="sm"
            onClick={() => {
              if (formOpen && !editingSession) {
                setFormOpen(false)
              } else {
                openCreate()
              }
            }}
          >
            {formOpen && !editingSession ? 'Tutup Form' : '+ Sesi Presensi'}
          </Button>
        )}
      </div>

      {notice && (
        <p role="status" className="mt-3 rounded-lg bg-emerald-50 px-3 py-2 text-sm text-emerald-700">
          {notice}
        </p>
      )}
      {error && (
        <p role="alert" className="mt-3 rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
          {error}
        </p>
      )}

      {canManage && formOpen && (
        <Card className="mt-3 p-4">
          <form onSubmit={handleSaveSession} className="space-y-3">
            <p className="text-sm font-semibold text-gray-700">
              {editingSession ? 'Edit Sesi Presensi' : 'Sesi Presensi Baru'}
            </p>
            <div className="grid gap-3 sm:grid-cols-2">
              <div>
                <Label htmlFor="attendance-title">Topik / Pertemuan</Label>
                <Input
                  id="attendance-title"
                  value={form.title}
                  onChange={(event) => setForm({ ...form, title: event.target.value })}
                  placeholder="contoh: Pertemuan 5 - Routing"
                  required
                />
              </div>
              <div>
                <Label htmlFor="attendance-date">Tanggal</Label>
                <Input
                  id="attendance-date"
                  type="date"
                  value={form.date}
                  onChange={(event) => setForm({ ...form, date: event.target.value })}
                  required
                />
              </div>
              <div>
                <Label htmlFor="attendance-start-time">Jam Mulai</Label>
                <Input
                  id="attendance-start-time"
                  type="time"
                  value={form.start_time}
                  onChange={(event) => setForm({ ...form, start_time: event.target.value })}
                  required
                />
              </div>
              <div>
                <Label htmlFor="attendance-end-time">Jam Selesai</Label>
                <Input
                  id="attendance-end-time"
                  type="time"
                  value={form.end_time}
                  onChange={(event) => setForm({ ...form, end_time: event.target.value })}
                  required
                />
              </div>
            </div>
            <div className="flex flex-wrap gap-2">
              <Button type="submit" size="sm" disabled={savingSession}>
                {savingSession
                  ? 'Menyimpan...'
                  : editingSession
                    ? 'Perbarui Sesi'
                    : 'Simpan Sesi'}
              </Button>
              <Button
                type="button"
                size="sm"
                variant="secondary"
                onClick={() => {
                  setFormOpen(false)
                  resetForm()
                }}
              >
                Batal
              </Button>
            </div>
          </form>
        </Card>
      )}

      {!canManage && summary && (
        <Card className="mt-3 p-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h3 className="text-sm font-semibold text-gray-900">Rekap Presensi Saya</h3>
              <p className="text-xs text-gray-600">
                {summary.total_sessions} pertemuan · Kehadiran {summary.percentage}%
              </p>
            </div>
            <StatusBadge
              status={summary.percentage >= 75 ? 'present' : 'absent'}
              label={`${summary.percentage}% hadir`}
            />
          </div>
          <div className="mt-3 grid grid-cols-2 gap-2 sm:grid-cols-4">
            {COUNT_ORDER.map((key) => (
              <div key={key} className="rounded-lg bg-gray-50 px-3 py-2 text-center">
                <p className="text-lg font-bold text-gray-900">{summary.counts?.[key] || 0}</p>
                <p className="text-xs text-gray-600">
                  {STATUS_OPTIONS.find((item) => item.value === key)?.label}
                </p>
              </div>
            ))}
          </div>
        </Card>
      )}

      <div className="mt-4 space-y-3">
        {sessions.length === 0 && (
          <Card className="p-6 text-center text-sm text-gray-600">
            Belum ada sesi presensi.
          </Card>
        )}
        {sessions.map((session) => {
          if (!canManage) {
            return (
              <StudentSessionCard
                key={`${session.id}-${session.my_status}-${session.my_note || ''}`}
                session={session}
                onCheckedIn={handleCheckedIn}
              />
            )
          }
          const isPanelOpen = panelSessionId === session.id
          const phase = sessionPhase(session)
          return (
            <Card key={session.id} className="p-4">
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div className="min-w-0">
                  <h3 className="font-semibold break-words text-gray-900">{session.title}</h3>
                  <p className="mt-0.5 text-xs text-gray-500">
                    {formatDate(session.date)} · {session.start_time}–{session.end_time}
                  </p>
                  <div className="mt-2 flex flex-wrap items-center gap-2">
                    <OpenBadge phase={phase} />
                    <CountBadges counts={session.counts} total={session.total_members} />
                  </div>
                </div>
                <div className="flex shrink-0 flex-wrap gap-2">
                  {phase !== 'ended' && (
                    <Button
                      size="sm"
                      variant={session.is_open ? 'secondary' : 'primary'}
                      disabled={togglingId === session.id}
                      onClick={() => handleToggleOpen(session)}
                    >
                      {togglingId === session.id
                        ? 'Memproses...'
                        : session.is_open
                          ? 'Tutup Presensi'
                          : 'Buka Presensi'}
                    </Button>
                  )}
                  <Button
                    size="sm"
                    variant={isPanelOpen ? 'secondary' : 'primary'}
                    onClick={() => (isPanelOpen ? closePanel() : openPanel(session))}
                  >
                    {isPanelOpen ? 'Tutup Panel' : 'Kelola Kehadiran'}
                  </Button>
                  <Button size="sm" variant="secondary" onClick={() => openEdit(session)}>
                    Edit
                  </Button>
                  <Button
                    size="sm"
                    variant="danger"
                    disabled={deletingId === session.id}
                    onClick={() => handleDeleteSession(session)}
                  >
                    {deletingId === session.id ? '...' : 'Hapus'}
                  </Button>
                </div>
              </div>

              {isPanelOpen && (
                <div className="mt-4 border-t border-gray-200 pt-4">
                  {panelLoading || !panel ? (
                    <p className="text-sm text-gray-600">Memuat presensi...</p>
                  ) : (
                    <>
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <p className="text-sm font-medium text-gray-700">
                          Kehadiran ({panel.total_members} mahasiswa)
                        </p>
                        <div className="flex flex-wrap gap-2">
                          <Button size="sm" variant="secondary" onClick={markAllPresent}>
                            Hadir Semua
                          </Button>
                          <Button
                            size="sm"
                            onClick={handleSaveRecords}
                            disabled={savingRecords}
                          >
                            {savingRecords ? 'Menyimpan...' : 'Simpan Presensi'}
                          </Button>
                        </div>
                      </div>
                      <div className="mt-3 overflow-x-auto">
                        <table className="w-full min-w-[36rem] text-left text-sm">
                          <thead className="border-b border-gray-200 text-xs text-gray-500 uppercase">
                            <tr>
                              <th className="py-2 pr-3">Mahasiswa</th>
                              <th className="py-2 pr-3">Status</th>
                              <th className="py-2">Catatan</th>
                            </tr>
                          </thead>
                          <tbody>
                            {(panel.records || []).length === 0 && (
                              <tr>
                                <td colSpan={3} className="py-3 text-gray-600">
                                  Belum ada mahasiswa terdaftar di mata kuliah ini.
                                </td>
                              </tr>
                            )}
                            {(panel.records || []).map((record) => (
                              <tr key={record.member_id} className="border-b border-gray-100">
                                <td className="py-2 pr-3">
                                  <p className="font-medium text-gray-900">
                                    {record.user.fullname}
                                  </p>
                                  <p className="text-xs text-gray-500">
                                    {record.user.username}
                                    {record.user.nim_nip ? ` · ${record.user.nim_nip}` : ''}
                                  </p>
                                </td>
                                <td className="py-2 pr-3">
                                  <Select
                                    aria-label={`Status presensi ${record.user.fullname}`}
                                    value={draft[record.member_id]?.status || 'absent'}
                                    onChange={(event) =>
                                      updateDraft(record.member_id, 'status', event.target.value)
                                    }
                                  >
                                    {STATUS_OPTIONS.map((option) => (
                                      <option key={option.value} value={option.value}>
                                        {option.label}
                                      </option>
                                    ))}
                                  </Select>
                                </td>
                                <td className="py-2">
                                  <Input
                                    aria-label={`Catatan presensi ${record.user.fullname}`}
                                    value={draft[record.member_id]?.note || ''}
                                    onChange={(event) =>
                                      updateDraft(record.member_id, 'note', event.target.value)
                                    }
                                    maxLength={200}
                                    placeholder="Opsional"
                                  />
                                </td>
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                    </>
                  )}
                </div>
              )}
            </Card>
          )
        })}
      </div>
    </div>
  )
}
