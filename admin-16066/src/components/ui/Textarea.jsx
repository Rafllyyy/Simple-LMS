export default function Textarea({ className = '', ...props }) {
  return (
    <textarea
      className={`block w-full rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900 placeholder:text-gray-500 focus:border-sky-700 focus:outline-none focus:ring-2 focus:ring-sky-700 ${className}`}
      {...props}
    />
  )
}
