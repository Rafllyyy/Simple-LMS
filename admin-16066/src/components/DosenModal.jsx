import { useState } from 'react'
import Modal from '@/components/Modal'
import Button from '@/components/ui/Button'
import Input from '@/components/ui/Input'
import Label from '@/components/ui/Label'
import Select from '@/components/ui/Select'

const EMPTY = { nidn: '', nama: '', mataKuliah: '', status: 'Aktif' }

function validate(form, existing, isEdit) {
  const errors = {}
  if (!isEdit) {
    if (!/^\d{10}$/.test(form.nidn)) {
      errors.nidn = 'NIDN harus tepat 10 digit angka.'
    } else if (existing.some((d) => d.nidn === form.nidn)) {
      errors.nidn = 'NIDN sudah terdaftar.'
    }
  }
  if (!form.nama.trim()) errors.nama = 'Nama wajib diisi.'
  if (!form.mataKuliah.trim()) errors.mataKuliah = 'Mata kuliah wajib diisi.'
  return errors
}

export default function DosenModal({ dosen, existing, onSave, onClose }) {
  const isEdit = Boolean(dosen)
  const [form, setForm] = useState(dosen ?? EMPTY)
  const [errors, setErrors] = useState({})

  const handleChange = (e) => {
    const { name, value } = e.target
    setForm({ ...form, [name]: name === 'nidn' ? value.replace(/\D/g, '') : value })
    setErrors({ ...errors, [name]: undefined })
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    const found = validate(form, existing, isEdit)
    setErrors(found)
    if (Object.keys(found).length > 0) return
    onSave({ ...form, nama: form.nama.trim(), mataKuliah: form.mataKuliah.trim() })
  }

  return (
    <Modal title={isEdit ? 'Edit Dosen' : 'Tambah Dosen'} onClose={onClose}>
      <form onSubmit={handleSubmit} noValidate>
        <div className="space-y-4 px-5 py-4">
          <div>
            <Label htmlFor="nidn">NIDN</Label>
            <Input
              id="nidn"
              name="nidn"
              inputMode="numeric"
              maxLength={10}
              placeholder="Masukkan 10 digit NIDN"
              value={form.nidn}
              onChange={handleChange}
              readOnly={isEdit}
              error={errors.nidn}
            />
          </div>
          <div>
            <Label htmlFor="nama">Nama</Label>
            <Input
              id="nama"
              name="nama"
              placeholder="Masukkan nama"
              value={form.nama}
              onChange={handleChange}
              error={errors.nama}
            />
          </div>
          <div>
            <Label htmlFor="mataKuliah">Mata Kuliah</Label>
            <Input
              id="mataKuliah"
              name="mataKuliah"
              placeholder="Masukkan mata kuliah"
              value={form.mataKuliah}
              onChange={handleChange}
              error={errors.mataKuliah}
            />
          </div>
          <div>
            <Label htmlFor="status">Status</Label>
            <Select id="status" name="status" value={form.status} onChange={handleChange}>
              <option value="Aktif">Aktif</option>
              <option value="Cuti">Cuti</option>
            </Select>
          </div>
        </div>
        <div className="flex justify-end gap-2 border-t border-gray-200 px-5 py-3">
          <Button variant="secondary" onClick={onClose}>
            Batal
          </Button>
          <Button type="submit">Simpan</Button>
        </div>
      </form>
    </Modal>
  )
}