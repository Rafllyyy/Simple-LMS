import { useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import StatusBadge from '@/components/StatusBadge'
import Button from '@/components/ui/Button'
import Card from '@/components/ui/Card'
import { getDosen } from '@/utils/storage'

function Row({ label, children }) {
  return (
    <div className="grid grid-cols-[6.5rem_1fr] items-center gap-3 border-b border-gray-100 py-2.5 text-sm">
      <dt className="text-gray-600">{label}</dt>
      <dd className="break-words text-gray-900">{children}</dd>
    </div>
  )
}

export default function DetailDosen() {
  const { nidn } = useParams()
  const navigate = useNavigate()
  const [list] = useState(getDosen)
  const dosen = list.find((d) => d.nidn === nidn)

  return (
    <Card className="max-w-lg p-5 shadow-sm">
      <h1 className="mb-2 text-lg font-bold text-gray-900">Detail Dosen</h1>

      {dosen ? (
        <dl>
          <Row label="NIDN">{dosen.nidn}</Row>
          <Row label="Nama">{dosen.nama}</Row>
          <Row label="Mata Kuliah">{dosen.mataKuliah}</Row>
          <Row label="Status">
            <StatusBadge status={dosen.status} />
          </Row>
        </dl>
      ) : (
        <p className="py-3 text-sm text-gray-700">Data dosen tidak ditemukan.</p>
      )}

      <Button variant="secondary" className="mt-4" onClick={() => navigate('/admin/dosen')}>
        ← Kembali
      </Button>
    </Card>
  )
}