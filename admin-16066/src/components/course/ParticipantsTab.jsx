import { useEffect, useState } from 'react'
import Badge from '@/components/Badge'
import Button from '@/components/ui/Button'
import Card from '@/components/ui/Card'
import Input from '@/components/ui/Input'
import Label from '@/components/ui/Label'
import { api } from '@/utils/api'

export default function ParticipantsTab({ course, canManage, onRefresh }) {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  const [username, setUsername] = useState('')
  const [saving, setSaving] = useState(false)

  const load = () => {
    setError('')
    api
      .participants(course.id)
      .then(setData)
      .catch((err) => setError(err.message))
  }

  useEffect(() => {
    let active = true
    api
      .participants(course.id)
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

  const handleAdd = async (event) => {
    event.preventDefault()
    setSaving(true)
    setError('')
    try {
      await api.addParticipant(course.id, { username })
      setUsername('')
      load()
      onRefresh?.()
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  const handleRemove = async (participant) => {
    if (!window.confirm(`Keluarkan ${participant.user.fullname} dari mata kuliah?`)) return
    setError('')
    try {
      await api.removeParticipant(course.id, participant.id)
      load()
      onRefresh?.()
    } catch (err) {
      setError(err.message)
    }
  }

  if (error && !data) {
    return <p className="text-sm text-red-700">{error}</p>
  }
  if (!data) {
    return <p className="text-sm text-gray-600">Memuat peserta...</p>
  }

  return (
    <div className="space-y-4">
      <Card className="p-4">
        <h2 className="text-base font-semibold text-gray-900">Peserta Mata Kuliah</h2>
        <p className="mt-1 text-sm text-gray-600">
          Dosen pengampu: <strong>{data.teacher.fullname}</strong>
        </p>
        {error && <p className="mt-2 text-sm text-red-700">{error}</p>}

        {canManage && (
          <form onSubmit={handleAdd} className="mt-3 flex flex-wrap items-end gap-2">
            <div className="min-w-48 flex-1">
              <Label htmlFor="participant-username">Tambah mahasiswa (username)</Label>
              <Input
                id="participant-username"
                value={username}
                onChange={(event) => setUsername(event.target.value)}
                placeholder="contoh: mhs1"
                required
              />
            </div>
            <Button type="submit" size="sm" disabled={saving}>
              {saving ? 'Menambahkan...' : 'Tambah Peserta'}
            </Button>
          </form>
        )}
      </Card>

      <div className="overflow-x-auto">
        <table className="w-full min-w-[28rem] text-left text-sm">
          <thead className="border-b border-gray-200 text-xs text-gray-500 uppercase">
            <tr>
              <th className="py-2 pr-3">Nama</th>
              <th className="py-2 pr-3">Username</th>
              <th className="py-2 pr-3">NIM/NIP</th>
              <th className="py-2">Aksi</th>
            </tr>
          </thead>
          <tbody>
            {data.participants.length === 0 && (
              <tr>
                <td colSpan={4} className="py-3 text-gray-600">
                  Belum ada mahasiswa terdaftar.
                </td>
              </tr>
            )}
            {data.participants.map((participant) => (
              <tr key={participant.id} className="border-b border-gray-100">
                <td className="py-2 pr-3">
                  <span className="font-medium text-gray-900">{participant.user.fullname}</span>
                  <Badge tone="neutral" className="ml-2">
                    {participant.user.nim_nip || '-'}
                  </Badge>
                </td>
                <td className="py-2 pr-3 text-gray-600">{participant.user.username}</td>
                <td className="py-2 pr-3 text-gray-600">{participant.user.nim_nip || '-'}</td>
                <td className="py-2">
                  {canManage && (
                    <Button
                      size="sm"
                      variant="danger"
                      onClick={() => handleRemove(participant)}
                    >
                      Keluarkan
                    </Button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
