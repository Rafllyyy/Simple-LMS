// Status dibaca dari teks dan bentuk titik (penuh = Aktif, kosong = Cuti),
// jadi tidak bergantung pada warna saja.
const STYLES = {
  Aktif: {
    badge: 'bg-green-50 text-green-800 ring-green-600/30',
    dot: 'bg-green-600',
  },
  Cuti: {
    badge: 'bg-gray-100 text-gray-700 ring-gray-400/50',
    dot: 'border-2 border-gray-500',
  },
}

export function StatusDot({ status }) {
  const style = STYLES[status] ?? STYLES.Cuti
  return <span aria-hidden="true" className={`h-2 w-2 shrink-0 rounded-full ${style.dot}`} />
}

export default function StatusBadge({ status }) {
  const style = STYLES[status] ?? STYLES.Cuti

  return (
    <span
      className={`inline-flex shrink-0 items-center gap-1.5 rounded-full px-2.5 py-0.5 text-xs font-medium ring-1 ring-inset ${style.badge}`}
    >
      <StatusDot status={status} />
      {status}
    </span>
  )
}