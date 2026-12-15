import { useEffect, useRef } from 'react'

export default function Modal({ title, onClose, children, widthClass = 'max-w-md' }) {
  const ref = useRef(null)

  useEffect(() => {
    const dialog = ref.current
    if (!dialog.open) dialog.showModal()
    dialog.querySelector('input:not([readonly])')?.focus()
  }, [])

  const handleBackdropClick = (e) => {
    if (e.target === ref.current) onClose()
  }

  return (
    <dialog
      ref={ref}
      aria-labelledby="modal-title"
      onClose={onClose}
      onClick={handleBackdropClick}
      className={`m-auto max-h-[90vh] w-[calc(100%-2rem)] ${widthClass} overflow-y-auto rounded-xl bg-white p-0 text-gray-900 shadow-xl backdrop:bg-black/50`}
    >
      <div className="flex items-center justify-between border-b border-gray-200 py-1 pr-2 pl-5">
        <h2 id="modal-title" className="text-base font-semibold">
          {title}
        </h2>
        <button
          type="button"
          onClick={onClose}
          aria-label="Tutup"
          className="inline-flex h-11 w-11 items-center justify-center rounded-lg text-xl text-gray-600 hover:bg-gray-100 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-sky-700"
        >
          ×
        </button>
      </div>
      {children}
    </dialog>
  )
}