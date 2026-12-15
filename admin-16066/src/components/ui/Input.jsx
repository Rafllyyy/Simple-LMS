export default function Input({ id, error, className = '', ...props }) {
  return (
    <>
      <input
        id={id}
        aria-invalid={error ? 'true' : undefined}
        aria-describedby={error ? `${id}-error` : undefined}
        className={`block min-h-11 w-full rounded-lg border bg-white px-3 text-sm text-gray-900 placeholder:text-gray-500 focus:border-sky-700 focus:outline-none focus:ring-2 focus:ring-sky-700 read-only:cursor-not-allowed read-only:bg-gray-100 read-only:text-gray-600 ${
          error ? 'border-red-600' : 'border-gray-300'
        } ${className}`}
        {...props}
      />
      {error && (
        <p id={`${id}-error`} className="mt-1 text-sm text-red-700">
          {error}
        </p>
      )}
    </>
  )
}