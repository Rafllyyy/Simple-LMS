import { useEffect, useState } from 'react'
import Badge from '@/components/Badge'
import Button from '@/components/ui/Button'
import Card from '@/components/ui/Card'
import { api } from '@/utils/api'
import { getToken } from '@/utils/session'

function scoreCell(value) {
  if (value === null || value === undefined) return '—'
  return value
}

function averageTone(value) {
  if (value === null || value === undefined) return 'neutral'
  if (value >= 80) return 'success'
  if (value >= 60) return 'warning'
  return 'danger'
}

function StudentGrades({ grades }) {
  const { me, assignments, quizzes } = grades

  if (!me) {
    return <p className="text-sm text-gray-600">Kamu tidak terdaftar di mata kuliah ini.</p>
  }

  return (
    <div className="space-y-4">
      <Card className="flex flex-wrap items-center justify-between gap-3 p-4">
        <div>
          <p className="text-sm text-gray-600">Rata-rata Nilai (%)</p>
          <p className="text-3xl font-bold text-gray-900">{me.average ?? '—'}</p>
        </div>
        <Badge tone={averageTone(me.average)}>
          {me.average === null ? 'Belum ada nilai' : me.average >= 80 ? 'Sangat baik' : me.average >= 60 ? 'Cukup' : 'Perlu perbaikan'}
        </Badge>
      </Card>

      <div className="overflow-x-auto">
        <table className="w-full min-w-[28rem] text-left text-sm">
          <thead className="border-b border-gray-200 text-xs text-gray-500 uppercase">
            <tr>
              <th className="py-2 pr-4">Komponen</th>
              <th className="py-2 pr-4">Jenis</th>
              <th className="py-2">Nilai</th>
            </tr>
          </thead>
          <tbody>
            {assignments.map((assignment) => (
              <tr key={`a-${assignment.id}`} className="border-b border-gray-100">
                <td className="py-2 pr-4">{assignment.title}</td>
                <td className="py-2 pr-4 text-gray-600">Tugas</td>
                <td className="py-2 font-semibold">
                  {scoreCell(me.assignment_scores[String(assignment.id)])}
                  {me.assignment_scores[String(assignment.id)] !== null && (
                    <span className="text-xs font-normal text-gray-500"> / {assignment.max_score}</span>
                  )}
                </td>
              </tr>
            ))}
            {quizzes.map((quiz) => (
              <tr key={`q-${quiz.id}`} className="border-b border-gray-100">
                <td className="py-2 pr-4">{quiz.title}</td>
                <td className="py-2 pr-4 text-gray-600">Kuis</td>
                <td className="py-2 font-semibold">
                  {scoreCell(me.quiz_scores[String(quiz.id)])}
                  {me.quiz_scores[String(quiz.id)] !== null && (
                    <span className="text-xs font-normal text-gray-500"> / 100</span>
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

function ClassGrades({ grades }) {
  const { students, assignments, quizzes } = grades

  if (students.length === 0) {
    return <p className="text-sm text-gray-600">Belum ada mahasiswa terdaftar.</p>
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full min-w-[52rem] text-left text-sm">
        <thead className="border-b border-gray-200 text-xs text-gray-500 uppercase">
          <tr>
            <th className="py-2 pr-3">Mahasiswa</th>
            {assignments.map((assignment, index) => (
              <th key={assignment.id} className="py-2 pr-3 whitespace-nowrap" title={assignment.title}>
                T{index + 1}
              </th>
            ))}
            {quizzes.map((quiz, index) => (
              <th key={quiz.id} className="py-2 pr-3 whitespace-nowrap" title={quiz.title}>
                K{index + 1}
              </th>
            ))}
            <th className="py-2">Rata-rata (%)</th>
          </tr>
        </thead>
        <tbody>
          {students.map((student) => (
            <tr key={student.member_id} className="border-b border-gray-100">
              <td className="py-2 pr-3">
                <p className="font-medium text-gray-900">{student.user.fullname}</p>
                <p className="text-xs text-gray-500">{student.user.nim_nip}</p>
              </td>
              {assignments.map((assignment) => (
                <td key={assignment.id} className="py-2 pr-3 tabular-nums">
                  {scoreCell(student.assignment_scores[String(assignment.id)])}
                </td>
              ))}
              {quizzes.map((quiz) => (
                <td key={quiz.id} className="py-2 pr-3 tabular-nums">
                  {scoreCell(student.quiz_scores[String(quiz.id)])}
                </td>
              ))}
              <td className="py-2">
                <Badge tone={averageTone(student.average)}>{student.average ?? '—'}</Badge>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="mt-2 text-xs text-gray-500">
        T = Tugas, K = Kuis. Nilai tugas ditampilkan sesuai nilai maksimalnya, sedangkan
        rata-rata dihitung dalam persen agar komponen dengan bobot berbeda tetap adil.
      </p>
    </div>
  )
}

export default function GradesTab({ course, role }) {
  const [grades, setGrades] = useState(null)
  const [error, setError] = useState('')
  const [exporting, setExporting] = useState(false)

  const handleExport = async () => {
    setExporting(true)
    setError('')
    try {
      const response = await fetch(api.gradesExportUrl(course.id), {
        headers: { Authorization: `Token ${getToken()}` },
      })
      if (!response.ok) throw new Error('Gagal mengekspor nilai.')
      const blob = await response.blob()
      const url = URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `nilai-${course.code || course.id}.csv`
      link.click()
      URL.revokeObjectURL(url)
    } catch (err) {
      setError(err.message)
    } finally {
      setExporting(false)
    }
  }

  useEffect(() => {
    let active = true
    api
      .grades(course.id)
      .then((data) => {
        if (active) setGrades(data.grades)
      })
      .catch((err) => {
        if (active) setError(err.message)
      })
    return () => {
      active = false
    }
  }, [course.id])

  if (error) {
    return (
      <p role="alert" className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
        {error}
      </p>
    )
  }
  if (!grades) {
    return <p className="text-sm text-gray-600">Memuat nilai...</p>
  }

  return (
    <div>
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-base font-semibold text-gray-900">Buku Nilai</h2>
        {role !== 'mahasiswa' && (
          <Button size="sm" variant="secondary" onClick={handleExport} disabled={exporting}>
            {exporting ? 'Mengekspor...' : 'Ekspor CSV'}
          </Button>
        )}
      </div>
      {role === 'mahasiswa' ? <StudentGrades grades={grades} /> : <ClassGrades grades={grades} />}
    </div>
  )
}
