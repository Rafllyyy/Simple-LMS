import { useEffect, useState } from 'react'
import Button from '@/components/ui/Button'
import Card from '@/components/ui/Card'
import Input from '@/components/ui/Input'
import Label from '@/components/ui/Label'
import { api } from '@/utils/api'
import { getUser, setSession, updateUser } from '@/utils/session'

export default function Profile() {
  const [user, setUser] = useState(getUser())
  const [profile, setProfile] = useState({
    username: '',
    first_name: '',
    last_name: '',
    email: '',
    nim_nip: '',
    phone: '',
  })
  const [passwords, setPasswords] = useState({ old_password: '', new_password: '' })
  const [notice, setNotice] = useState('')
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)
  const [changing, setChanging] = useState(false)

  useEffect(() => {
    let active = true
    api
      .me()
      .then((data) => {
        if (!active) return
        setUser(data.user)
        updateUser(data.user)
        setProfile({
          username: data.user.username,
          first_name: data.user.fullname?.split(' ')[0] || '',
          last_name: data.user.fullname?.split(' ').slice(1).join(' ') || '',
          email: data.user.email || '',
          nim_nip: data.user.nim_nip || '',
          phone: '',
        })
      })
      .catch((err) => {
        if (active) setError(err.message)
      })
    return () => {
      active = false
    }
  }, [])

  const handleProfile = async (event) => {
    event.preventDefault()
    setSaving(true)
    setError('')
    setNotice('')
    try {
      const data = await api.updateMe(profile)
      setUser(data.user)
      updateUser(data.user)
      setNotice('Profil berhasil diperbarui.')
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  const handlePassword = async (event) => {
    event.preventDefault()
    setChanging(true)
    setError('')
    setNotice('')
    try {
      const data = await api.changePassword(passwords.old_password, passwords.new_password)
      setSession(data.token, user)
      setPasswords({ old_password: '', new_password: '' })
      setNotice('Password berhasil diubah. Sesi token diperbarui otomatis.')
    } catch (err) {
      setError(err.message)
    } finally {
      setChanging(false)
    }
  }

  return (
    <>
      <h1 className="text-xl font-bold text-gray-900">Profil Saya</h1>
      <p className="mt-1 text-sm text-gray-600">
        {user?.fullname} · {user?.role_label}
      </p>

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

      <Card className="mt-4 p-4">
        <h2 className="text-base font-semibold text-gray-900">Data Profil</h2>
        <form onSubmit={handleProfile} className="mt-3 space-y-3">
          <div className="grid gap-3 sm:grid-cols-2">
            <div>
              <Label htmlFor="profile-username">Username</Label>
              <Input
                id="profile-username"
                value={profile.username}
                onChange={(event) => setProfile({ ...profile, username: event.target.value })}
                required
              />
            </div>
            <div>
              <Label htmlFor="profile-email">Email</Label>
              <Input
                id="profile-email"
                type="email"
                value={profile.email}
                onChange={(event) => setProfile({ ...profile, email: event.target.value })}
              />
            </div>
          </div>
          <div className="grid gap-3 sm:grid-cols-2">
            <div>
              <Label htmlFor="profile-first">Nama depan</Label>
              <Input
                id="profile-first"
                value={profile.first_name}
                onChange={(event) => setProfile({ ...profile, first_name: event.target.value })}
              />
            </div>
            <div>
              <Label htmlFor="profile-last">Nama belakang</Label>
              <Input
                id="profile-last"
                value={profile.last_name}
                onChange={(event) => setProfile({ ...profile, last_name: event.target.value })}
              />
            </div>
          </div>
          <div className="grid gap-3 sm:grid-cols-2">
            <div>
              <Label htmlFor="profile-nim">NIM/NIP</Label>
              <Input
                id="profile-nim"
                value={profile.nim_nip}
                onChange={(event) => setProfile({ ...profile, nim_nip: event.target.value })}
              />
            </div>
            <div>
              <Label htmlFor="profile-phone">Telepon</Label>
              <Input
                id="profile-phone"
                value={profile.phone}
                onChange={(event) => setProfile({ ...profile, phone: event.target.value })}
              />
            </div>
          </div>
          <Button type="submit" size="sm" disabled={saving}>
            {saving ? 'Menyimpan...' : 'Simpan Profil'}
          </Button>
        </form>
      </Card>

      <Card className="mt-4 p-4">
        <h2 className="text-base font-semibold text-gray-900">Ganti Password</h2>
        <form onSubmit={handlePassword} className="mt-3 space-y-3">
          <div className="grid gap-3 sm:grid-cols-2">
            <div>
              <Label htmlFor="old-password">Password lama</Label>
              <Input
                id="old-password"
                type="password"
                value={passwords.old_password}
                onChange={(event) =>
                  setPasswords({ ...passwords, old_password: event.target.value })
                }
                required
              />
            </div>
            <div>
              <Label htmlFor="new-password">Password baru</Label>
              <Input
                id="new-password"
                type="password"
                value={passwords.new_password}
                onChange={(event) =>
                  setPasswords({ ...passwords, new_password: event.target.value })
                }
                required
              />
            </div>
          </div>
          <Button type="submit" size="sm" disabled={changing}>
            {changing ? 'Menyimpan...' : 'Ganti Password'}
          </Button>
        </form>
      </Card>
    </>
  )
}
