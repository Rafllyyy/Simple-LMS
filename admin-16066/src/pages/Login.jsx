import { useState } from 'react'
import { Navigate, useNavigate } from 'react-router-dom'
import Button from '@/components/ui/Button'
import Card from '@/components/ui/Card'
import Input from '@/components/ui/Input'
import Label from '@/components/ui/Label'
import { APP_NAME } from '@/data/dosen'
import { api } from '@/utils/api'
import { getToken, setSession } from '@/utils/session'

const DEMO_ACCOUNTS = import.meta.env.DEV
  ? [
      { role: 'Dosen', username: 'dosen1', password: 'dosen123' },
      { role: 'Mahasiswa', username: 'mhs1', password: 'mhs123' },
      { role: 'Admin', username: 'admin', password: 'admin123' },
    ]
  : []

export default function Login() {
  const navigate = useNavigate()
  const [form, setForm] = useState({ username: '', password: '' })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  if (getToken()) {
    return <Navigate to="/admin/dashboard" replace />
  }

  const handleChange = (event) => {
    setForm({ ...form, [event.target.name]: event.target.value })
    setError('')
  }

  const handleSubmit = async (event) => {
    event.preventDefault()
    setLoading(true)
    setError('')
    try {
      const data = await api.login(form.username.trim(), form.password)
      setSession(data.token, data.user)
      navigate('/admin/dashboard', { replace: true })
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const fillDemo = (account) => {
    setForm({ username: account.username, password: account.password })
    setError('')
  }

  return (
    <Card className="w-full max-w-md p-6 shadow-lg">
      <h1 className="text-center text-2xl font-bold text-sky-700">{APP_NAME}</h1>
      <p className="mt-1 text-center text-sm text-gray-600">
        LMS ala Kulino — silakan login untuk melanjutkan
      </p>

      {error && (
        <div
          role="alert"
          className="mt-4 rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700"
        >
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} noValidate className="mt-6 space-y-4">
        <div>
          <Label htmlFor="username">Username</Label>
          <Input
            id="username"
            name="username"
            autoComplete="username"
            placeholder="Masukkan username"
            value={form.username}
            onChange={handleChange}
            required
          />
        </div>
        <div>
          <Label htmlFor="password">Password</Label>
          <Input
            id="password"
            name="password"
            type="password"
            autoComplete="current-password"
            placeholder="Masukkan password"
            value={form.password}
            onChange={handleChange}
            required
          />
        </div>
        <Button type="submit" className="w-full" disabled={loading}>
          {loading ? 'Memproses...' : 'Login'}
        </Button>
      </form>

      {DEMO_ACCOUNTS.length > 0 && (
        <div className="mt-6 border-t border-gray-200 pt-4">
          <p className="text-xs font-semibold tracking-wide text-gray-500 uppercase">
            Akun demo
          </p>
          <div className="mt-2 grid gap-2">
            {DEMO_ACCOUNTS.map((account) => (
              <button
                key={account.username}
                type="button"
                onClick={() => fillDemo(account)}
                className="flex items-center justify-between rounded-lg border border-gray-200 px-3 py-2 text-left text-xs text-gray-700 hover:border-sky-400 hover:bg-sky-50"
              >
                <span className="font-semibold">{account.role}</span>
                <span className="font-mono text-gray-500">
                  {account.username} / {account.password}
                </span>
              </button>
            ))}
          </div>
        </div>
      )}
    </Card>
  )
}
