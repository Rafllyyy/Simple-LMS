export default function Select({ className = '', children, ...props }) {
  return (
    <select
      className={`block min-h-11 w-full rounded-lg border border-gray-300 bg-white px-3 text-sm text-gray-900 focus:border-sky-700 focus:outline-none focus:ring-2 focus:ring-sky-700 ${className}`}
      {...props}
    >
      {children}
    </select>
  )
}