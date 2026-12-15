import { Link } from 'react-router-dom'
import { RoleBadge } from '@/components/Badge'
import Card from '@/components/ui/Card'

function Stat({ label, value }) {
  return (
    <div className="rounded-lg bg-gray-50 px-2 py-1.5 text-center">
      <p className="text-sm font-bold text-gray-900">{value}</p>
      <p className="text-[11px] text-gray-600">{label}</p>
    </div>
  )
}

export default function CourseCard({ course }) {
  return (
    <Card className="flex h-full flex-col p-4 shadow-sm transition-shadow hover:shadow-md">
      <div className="flex items-start justify-between gap-2">
        <div className="min-w-0">
          {course.code && (
            <p className="text-xs font-semibold tracking-wide text-sky-700">{course.code}</p>
          )}
          <h2 className="font-semibold break-words text-gray-900">{course.name}</h2>
          <p className="mt-0.5 text-xs text-gray-600">{course.teacher.fullname}</p>
        </div>
        <RoleBadge role={course.role} />
      </div>

      <p className="mt-2 line-clamp-2 text-sm text-gray-700">{course.description}</p>

      <div className="mt-3 grid grid-cols-4 gap-1.5">
        <Stat label="Materi" value={course.content_count} />
        <Stat label="Tugas" value={course.assignment_count} />
        <Stat label="Kuis" value={course.quiz_count} />
        <Stat label="Anggota" value={course.member_count} />
      </div>

      <Link
        to={`/admin/courses/${course.id}`}
        className="mt-4 inline-flex min-h-9 items-center justify-center rounded-lg bg-sky-700 px-3 text-sm font-semibold text-white hover:bg-sky-800"
      >
        Buka Mata Kuliah
      </Link>
    </Card>
  )
}
