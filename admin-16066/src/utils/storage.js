import { INITIAL_DOSEN } from '@/data/dosen'

const AUTH_KEY = 'auth_user'
const DOSEN_KEY = 'dosen'

export function getAuth() {
  try {
    return JSON.parse(localStorage.getItem(AUTH_KEY))
  } catch {
    return null
  }
}

export function setAuth(user) {
  localStorage.setItem(AUTH_KEY, JSON.stringify(user))
}

export function clearAuth() {
  localStorage.removeItem(AUTH_KEY)
}

export function saveDosen(list) {
  localStorage.setItem(DOSEN_KEY, JSON.stringify(list))
}

// Seed ditulis ke localStorage saat pertama dibaca, supaya Dashboard
// sudah punya data sebelum halaman Dosen pernah dibuka.
export function getDosen() {
  try {
    const list = JSON.parse(localStorage.getItem(DOSEN_KEY))
    if (Array.isArray(list)) return list
  } catch {
    // data rusak, jatuh ke seed di bawah
  }
  saveDosen(INITIAL_DOSEN)
  return INITIAL_DOSEN
}