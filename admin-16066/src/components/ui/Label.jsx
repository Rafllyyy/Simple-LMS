export default function Label({ className = '', ...props }) {
  return (
    <label
      className={`mb-1 block text-sm font-medium text-gray-700 ${className}`}
      {...props}
    />
  )
}