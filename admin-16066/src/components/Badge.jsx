const STYLES = {
  admin: 'bg-purple-100 text-purple-700',
  dosen: 'bg-sky-100 text-sky-700',
  mahasiswa: 'bg-emerald-100 text-emerald-700',
  neutral: 'bg-gray-100 text-gray-700',
  warning: 'bg-amber-100 text-amber-700',
  danger: 'bg-red-100 text-red-700',
  success: 'bg-emerald-100 text-emerald-700',
}

export default function Badge({ tone = 'neutral', className = '', children }) {
  return (
    <span
      className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold ${STYLES[tone] || STYLES.neutral} ${className}`}
    >
      {children}
    </span>
  )
}

export function RoleBadge({ role, label }) {
  return <Badge tone={role}>{label || role}</Badge>
}
