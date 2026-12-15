import { useEffect, useState } from 'react'
import Badge from '@/components/Badge'
import Modal from '@/components/Modal'
import Button from '@/components/ui/Button'
import Card from '@/components/ui/Card'
import Input from '@/components/ui/Input'
import Label from '@/components/ui/Label'
import Select from '@/components/ui/Select'
import { api } from '@/utils/api'

const EMPTY = {
  username: '',
  password: '',
  first_name: '',
  last_name: '',
  email: '',
  role: 'mahasiswa',
  nim_nip: '',
  phone: '',
}

export default function Users() {
  const [users, setUsers] = useState(null)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [search, setSearch] = useState('')
  const [query, setQuery] = useState('')
  const [roleFilter, setRoleFilter] = useState('')
  const [open, setOpen] = useState(false)
  const [editing, setEditing] = useState(null)
  const [form, setForm] = useState(EMPTY)
  const [formError, setFormError] = useState('')
  const [saving, setSaving] = useState(false)

  const load = () => {
    setError('')
    const params = new URLSearchParams()
    if (query) params.set('q', query)
    if (roleFilter) params.set('role', roleFilter)
    const suffix = params.toString() ? `?${params.toString()}` : ''
    api
      .users(suffix)
      .then((data) => setUsers(data.users))
      .catch((err) => setError(err.message))
  }

  useEffect(() => {
    let active = true
    const params = new URLSearchParams()
    if (query) params.set('q', query)
    if (roleFilter) params.set('role', roleFilter)
    const suffix = params.toString() ? `?${params.toString()}` : ''
    api
      .users(suffix)
      .then((data) => {
        if (active) setUsers(data.users)
      })
      .catch((err) => {
        if (active) setError(err.message)
      })
    return () => {
      active = false
    }
  }, [query, roleFilter])

  const startCreate = () => {
    setEditing(null)
    setForm(EMPTY)
    setFormError('')
    setOpen(true)
  }

  const startEdit = (user) => {
    setEditing(user)
    setForm({
      username: user.username,
      password: '',
      first_name: user.fullname?.split(' ')[0] || '',
      last_name: user.fullname?.split(' ').slice(1).join(' ') || '',
      email: user.email || '',
      role: user.role,
      nim_nip: user.nim_nip || '',
      phone: '',
    })
    setFormError('')
    setOpen(true)
  }

  const handleSubmit = async (event) => {
    event.preventDefault()
    setSaving(true)
    setFormError('')
    try {
      if (editing) {
        const payload = { ...form }
        if (!payload.password) delete payload.password
        await api.updateUser(editing.id, payload)
        setNotice(`Pengguna ${payload.username} diperbarui.`)
      } else {
        await api.createUser(form)
        setNotice(`Pengguna ${form.username} dibuat.`)
      }
      setOpen(false)
      load()
    } catch (err) {
      setFormError(err.message)
    } finally {
      setSaving(false)
    }
  }

  const handleDelete = async (user) => {
    if (!window.confirm(`Hapus pengguna "${user.username}"?`)) return
    setError('')
    try {
      await api.deleteUser(user.id)
      setNotice(`Pengguna ${user.username} dihapus.`)
      load()
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-gray-900">Manajemen Pengguna</h1>
          <p className="mt-1 text-sm text-gray-600">Kelola akun admin, dosen, dan mahasiswa.</p>
        </div>
        <Button onClick={startCreate}>+ Tambah Pengguna</Button>
      </div>

      {notice && (
        <p role="status" className="mt-4 rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm text-emerald-700">
          {notice}
        </p>
      )}
      {error && (
        <p role="alert" className="mt-4 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
          {error}
        </p>
      )}

      <form
        onSubmit={(event) => {
          event.preventDefault()
          setQuery(search.trim())
        }}
        className="mt-4 flex flex-wrap gap-2"
      >
        <Input
          aria-label="Cari pengguna"
          placeholder="Cari username, nama, atau email..."
          value={search}
          onChange={(event) => setSearch(event.target.value)}
          className="max-w-sm flex-1"
        />
        <Select
          aria-label="Filter role"
          value={roleFilter}
          onChange={(event) => setRoleFilter(event.target.value)}
        >
          <option value="">Semua role</option>
          <option value="admin">Admin</option>
          <option value="dosen">Dosen</option>
          <option value="mahasiswa">Mahasiswa</option>
        </Select>
        <Button type="submit" variant="secondary">
          Cari
        </Button>
      </form>

      <Card className="mt-4 overflow-x-auto p-4">
        {!users && !error && <p className="text-sm text-gray-600">Memuat pengguna...</p>}
        {users && (
          <table className="w-full min-w-[40rem] text-left text-sm">
            <thead className="border-b border-gray-200 text-xs text-gray-500 uppercase">
              <tr>
                <th className="py-2 pr-3">Nama</th>
                <th className="py-2 pr-3">Username</th>
                <th className="py-2 pr-3">Role</th>
                <th className="py-2 pr-3">Email</th>
                <th className="py-2">Aksi</th>
              </tr>
            </thead>
            <tbody>
              {users.length === 0 && (
                <tr>
                  <td colSpan={5} className="py-3 text-gray-600">
                    Tidak ada pengguna yang cocok.
                  </td>
                </tr>
              )}
              {users.map((user) => (
                <tr key={user.id} className="border-b border-gray-100">
                  <td className="py-2 pr-3 font-medium text-gray-900">{user.fullname}</td>
                  <td className="py-2 pr-3 text-gray-600">{user.username}</td>
                  <td className="py-2 pr-3">
                    <Badge tone={user.role === 'admin' ? 'danger' : user.role === 'dosen' ? 'dosen' : 'mahasiswa'}>
                      {user.role_label}
                    </Badge>
                  </td>
                  <td className="py-2 pr-3 text-gray-600">{user.email || '-'}</td>
                  <td className="py-2">
                    <span className="flex gap-2">
                      <Button size="sm" variant="secondary" onClick={() => startEdit(user)}>
                        Edit
                      </Button>
                      <Button size="sm" variant="danger" onClick={() => handleDelete(user)}>
                        Hapus
                      </Button>
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </Card>

      {open && (
        <Modal
          title={editing ? `Edit ${editing.username}` : 'Tambah Pengguna'}
          onClose={() => setOpen(false)}
          widthClass="max-w-lg"
        >
          <form onSubmit={handleSubmit}>
            <div className="space-y-3 px-5 py-4">
              {formError && (
                <p role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">
                  {formError}
                </p>
              )}
              <div className="grid gap-3 sm:grid-cols-2">
                <div>
                  <Label htmlFor="user-username">Username</Label>
                  <Input
                    id="user-username"
                    value={form.username}
                    onChange={(event) => setForm({ ...form, username: event.target.value })}
                    required
                  />
                </div>
                <div>
                  <Label htmlFor="user-role">Role</Label>
                  <Select
                    id="user-role"
                    value={form.role}
                    onChange={(event) => setForm({ ...form, role: event.target.value })}
                  >
                    <option value="mahasiswa">Mahasiswa</option>
                    <option value="dosen">Dosen</option>
                    <option value="admin">Admin</option>
                  </Select>
                </div>
              </div>
              <div className="grid gap-3 sm:grid-cols-2">
                <div>
                  <Label htmlFor="user-first">Nama depan</Label>
                  <Input
                    id="user-first"
                    value={form.first_name}
                    onChange={(event) => setForm({ ...form, first_name: event.target.value })}
                  />
                </div>
                <div>
                  <Label htmlFor="user-last">Nama belakang</Label>
                  <Input
                    id="user-last"
                    value={form.last_name}
                    onChange={(event) => setForm({ ...form, last_name: event.target.value })}
                  />
                </div>
              </div>
              <div>
                <Label htmlFor="user-email">Email</Label>
                <Input
                  id="user-email"
                  type="email"
                  value={form.email}
                  onChange={(event) => setForm({ ...form, email: event.target.value })}
                />
              </div>
              <div className="grid gap-3 sm:grid-cols-2">
                <div>
                  <Label htmlFor="user-nim">NIM/NIP</Label>
                  <Input
                    id="user-nim"
                    value={form.nim_nip}
                    onChange={(event) => setForm({ ...form, nim_nip: event.target.value })}
                  />
                </div>
                <div>
                  <Label htmlFor="user-phone">Telepon</Label>
                  <Input
                    id="user-phone"
                    value={form.phone}
                    onChange={(event) => setForm({ ...form, phone: event.target.value })}
                  />
                </div>
              </div>
              <div>
                <Label htmlFor="user-password">
                  {editing ? 'Password baru (kosongkan jika tidak diubah)' : 'Password'}
                </Label>
                <Input
                  id="user-password"
                  type="password"
                  value={form.password}
                  onChange={(event) => setForm({ ...form, password: event.target.value })}
                  required={!editing}
                />
              </div>
            </div>
            <div className="flex justify-end gap-2 border-t border-gray-200 px-5 py-3">
              <Button variant="secondary" onClick={() => setOpen(false)}>
                Batal
              </Button>
              <Button type="submit" disabled={saving}>
                {saving ? 'Menyimpan...' : 'Simpan'}
              </Button>
            </div>
          </form>
        </Modal>
      )}
    </>
  )
}
