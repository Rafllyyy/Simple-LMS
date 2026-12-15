import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import DosenModal from '@/components/DosenModal'
import Modal from '@/components/Modal'
import StatusBadge from '@/components/StatusBadge'
import Button from '@/components/ui/Button'
import Card from '@/components/ui/Card'
import Input from '@/components/ui/Input'
import { getDosen, saveDosen } from '@/utils/storage'

export default function Dosen() {
  const navigate = useNavigate()
  const [dosen, setDosen] = useState([])
  const [loadState, setLoadState] = useState('loading')
  const [loadKey, setLoadKey] = useState(0)
  const [search, setSearch] = useState('')
  const [formModal, setFormModal] = useState(null)
  const [deleteTarget, setDeleteTarget] = useState(null)

  useEffect(() => {
    const timer = setTimeout(() => {
      try {
        setDosen(getDosen())
        setLoadState('ready')
      } catch {
        setLoadState('error')
      }
    }, 500)
    return () => clearTimeout(timer)
  }, [loadKey])

  const retry = () => {
    setLoadState('loading')
    setLoadKey((k) => k + 1)
  }

  const commit = (next) => {
    setDosen(next)
    saveDosen(next)
  }

  const handleSave = (data) => {
    const exists = dosen.some((d) => d.nidn === data.nidn)
    commit(exists ? dosen.map((d) => (d.nidn === data.nidn ? data : d)) : [...dosen, data])
    setFormModal(null)
  }

  const confirmDelete = () => {
    commit(dosen.filter((d) => d.nidn !== deleteTarget.nidn))
    setDeleteTarget(null)
  }

  const keyword = search.trim().toLowerCase()
  const filtered = dosen.filter((d) => d.nama.toLowerCase().includes(keyword))

  return (
    <>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-xl font-bold text-gray-900">Daftar Dosen</h1>
        <Button disabled={loadState !== 'ready'} onClick={() => setFormModal({ data: null })}>
          + Tambah Dosen
        </Button>
      </div>

      <div className="mt-4 sm:max-w-xs">
        <Input
          type="search"
          aria-label="Cari nama dosen"
          placeholder="Cari nama dosen..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
      </div>

      <div className="mt-4">
        {loadState === 'loading' && (
          <p role="status" className="text-sm text-gray-600">
            Memuat data dosen...
          </p>
        )}

        {loadState === 'error' && (
          <div
            role="alert"
            className="rounded-lg border border-red-200 bg-red-50 px-3 py-3 text-sm text-red-700"
          >
            <p>Data dosen gagal dimuat.</p>
            <Button size="sm" variant="secondary" className="mt-2" onClick={retry}>
              Coba lagi
            </Button>
          </div>
        )}

        {loadState === 'ready' && filtered.length === 0 && (
          <p className="text-sm text-gray-600">
            {dosen.length === 0
              ? 'Belum ada data dosen. Klik "+ Tambah Dosen" untuk menambahkan.'
              : `Tidak ada dosen dengan nama "${search.trim()}".`}
          </p>
        )}

        {loadState === 'ready' && filtered.length > 0 && (
          <ul className="grid gap-4 sm:grid-cols-2">
            {filtered.map((d) => (
              <li key={d.nidn}>
                <Card className="flex h-full flex-col p-4 shadow-sm">
                  <div className="flex items-start justify-between gap-2">
                    <div className="min-w-0">
                      <h2 className="font-semibold break-words text-gray-900">{d.nama}</h2>
                      <p className="text-xs text-gray-600">NIDN {d.nidn}</p>
                    </div>
                    <StatusBadge status={d.status} />
                  </div>
                  <p className="mt-3 text-sm text-gray-700">{d.mataKuliah}</p>
                  <div className="mt-auto grid grid-cols-3 gap-2 pt-4">
                    <Button
                      size="sm"
                      aria-label={`Detail ${d.nama}`}
                      onClick={() => navigate(`/admin/dosen/${d.nidn}`)}
                    >
                      Detail
                    </Button>
                    <Button
                      size="sm"
                      variant="warning"
                      aria-label={`Edit ${d.nama}`}
                      onClick={() => setFormModal({ data: d })}
                    >
                      Edit
                    </Button>
                    <Button
                      size="sm"
                      variant="danger"
                      disabled={d.status === 'Aktif'}
                      aria-label={
                        d.status === 'Aktif'
                          ? `Hapus ${d.nama} (tidak bisa, dosen masih aktif)`
                          : `Hapus ${d.nama}`
                      }
                      title={d.status === 'Aktif' ? 'Dosen aktif tidak boleh dihapus' : undefined}
                      onClick={() => setDeleteTarget(d)}
                    >
                      Hapus
                    </Button>
                  </div>
                </Card>
              </li>
            ))}
          </ul>
        )}
      </div>

      {formModal && (
        <DosenModal
          dosen={formModal.data}
          existing={dosen}
          onSave={handleSave}
          onClose={() => setFormModal(null)}
        />
      )}

      {deleteTarget && (
        <Modal title="Hapus Dosen" onClose={() => setDeleteTarget(null)}>
          <p className="px-5 py-4 text-sm text-gray-700">
            Hapus data <strong>{deleteTarget.nama}</strong>? Tindakan ini tidak bisa dibatalkan.
          </p>
          <div className="flex justify-end gap-2 border-t border-gray-200 px-5 py-3">
            <Button variant="secondary" onClick={() => setDeleteTarget(null)}>
              Batal
            </Button>
            <Button variant="danger" onClick={confirmDelete}>
              Hapus
            </Button>
          </div>
        </Modal>
      )}
    </>
  )
}