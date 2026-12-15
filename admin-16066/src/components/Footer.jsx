import { APP_NAME } from '@/data/dosen'

const YEAR = new Date().getFullYear()

export default function Footer() {
  return (
    <footer className="py-4 text-center text-xs text-gray-600">
      © {YEAR} {APP_NAME}
    </footer>
  )
}