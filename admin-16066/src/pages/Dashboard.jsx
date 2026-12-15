import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import CourseCard from '@/components/CourseCard'
import Card from '@/components/ui/Card'
import { api } from '@/utils/api'

const METRICS = {
  mahasiswa: (stats) => [
    { label: 'Mata Kuliah', value: stats.courses, caption: 'diikuti' },
    { label: 'Tugas Belum Dikumpul', value: stats.assignments_pending, caption: 'perlu dikerjakan' },
    { label: 'Tugas Selesai', value: stats.assignments_done, caption: 'sudah dikumpulkan' },
    { label: 'Kuis Tersedia', value: Math.max(stats.quizzes - stats.quizzes_done, 0), caption: 'belum dikerjakan' },
  ],
  dosen: (stats) => [
    { label: 'Mata Kuliah', value: stats.courses, caption: 'diampu' },
    { label: 'Mahasiswa', value: stats.students, caption: 'terdaftar' },
    { label: 'Tugas', value: stats.assignments, caption: 'dibuat' },
    { label: 'Belum Dinilai', value: stats.ungraded, caption: 'pengumpulan' },
  ],
  admin: (stats) => [
    { label: 'Mata Kuliah', value: stats.courses, caption: 'aktif' },
    { label: 'Pengguna', value: stats.users, caption: 'non-admin' },
    { label: 'Mahasiswa', value: stats.students, caption: 'terdaftar' },
    { label: 'Dosen', value: stats.lecturers, caption: 'terdaftar' },
  ],
}

function MetricCard({ metric, index }) {
  const featured = index === 0
  return (
    <Card tone={featured ? 'brand' : 'default'} className="p-5 shadow-sm">
      <p className={`text-sm font-medium ${featured ? 'text-sky-50' : 'text-gray-700'}`}>
        {metric.label}
      </p>
      <p className={`mt-2 text-4xl font-bold tabular-nums ${featured ? 'text-white' : 'text-gray-900'}`}>
        {metric.value}
      </p>
      <p className={`mt-1 text-xs ${featured ? 'text-sky-100' : 'text-gray-600'}`}>
        {metric.caption}
      </p>
    </Card>
  )
}

export default function Dashboard() {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true
    api
      .dashboard()
      .then((result) => {
        if (active) setData(result)
      })
      .catch((err) => {
        if (active) setError(err.message)
      })
    return () => {
      active = false
    }
  }, [])

  if (error) {
    return (
      <div
        role="alert"
        className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700"
      >
        {error}
      </div>
    )
  }

  if (!data) {
    return <p className="text-sm text-gray-600">Memuat dashboard...</p>
  }

  const metrics = (METRICS[data.user.role] || METRICS.mahasiswa)(data.stats)

  return (
    <>
      <div className="flex flex-wrap items-end justify-between gap-2">
        <div>
          <h1 className="text-xl font-bold text-gray-900">
            Halo, {data.user.fullname}
          </h1>
          <p className="mt-1 text-sm text-gray-600">
            Ringkasan aktivitas sebagai {data.user.role_label}
          </p>
        </div>
        <Link to="/admin/courses" className="text-sm font-semibold text-sky-700 underline">
          Lihat semua mata kuliah
        </Link>
      </div>

      <div className="mt-5 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {metrics.map((metric, index) => (
          <MetricCard key={metric.label} metric={metric} index={index} />
        ))}
      </div>

      <div className="mt-8 flex items-center justify-between">
        <h2 className="text-base font-semibold text-gray-900">Mata kuliah terbaru</h2>
        <Link to="/admin/courses" className="text-sm text-sky-700 hover:underline">
          Semua
        </Link>
      </div>

      {data.courses.length === 0 ? (
        <p className="mt-3 text-sm text-gray-600">
          Belum ada mata kuliah. {data.user.role === 'mahasiswa' && 'Gabung lewat menu Mata Kuliah.'}
        </p>
      ) : (
        <div className="mt-3 grid gap-4 sm:grid-cols-2">
          {data.courses.map((course) => (
            <CourseCard key={course.id} course={course} />
          ))}
        </div>
      )}
    </>
  )
}
