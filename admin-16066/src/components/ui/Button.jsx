const VARIANTS = {
  primary: 'bg-sky-700 text-white hover:bg-sky-800 focus-visible:ring-sky-700',
  warning: 'bg-amber-400 text-gray-900 hover:bg-amber-500 focus-visible:ring-amber-500',
  danger: 'bg-red-600 text-white hover:bg-red-700 focus-visible:ring-red-600',
  secondary: 'bg-gray-600 text-white hover:bg-gray-700 focus-visible:ring-gray-600',
  light:
    'bg-white text-sky-800 hover:bg-sky-50 focus-visible:ring-sky-200 focus-visible:ring-offset-sky-700',
}

const SIZES = {
  md: 'min-h-11 px-4 text-sm',
  sm: 'min-h-11 px-3 text-xs sm:min-h-9',
}

export default function Button({
  variant = 'primary',
  size = 'md',
  type = 'button',
  className = '',
  ...props
}) {
  return (
    <button
      type={type}
      className={`inline-flex items-center justify-center rounded-lg font-semibold transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:bg-gray-200 disabled:text-gray-500 disabled:hover:bg-gray-200 ${SIZES[size]} ${VARIANTS[variant]} ${className}`}
      {...props}
    />
  )
}