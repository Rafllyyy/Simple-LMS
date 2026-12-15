import { useNavigate } from 'react-router-dom'
import Button from '@/components/ui/Button'

export default function NotFound() {
  const navigate = useNavigate()

  return (
    <div className="flex min-h-[60vh] flex-col items-center justify-center px-4 text-center">
      <p className="text-6xl font-bold text-sky-700">404</p>
      <h1 className="mt-2 text-lg font-semibold text-gray-800">Halaman tidak ditemukan.</h1>
      <p className="mt-1 mb-6 text-sm text-gray-600">
        Alamat yang kamu buka tidak terdaftar di aplikasi ini.
      </p>
      <Button onClick={() => navigate('/admin/dashboard')}>Ke Dashboard</Button>
    </div>
  )
}