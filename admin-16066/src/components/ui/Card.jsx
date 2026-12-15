const TONES = {
  default: 'border-gray-200 bg-white',
  brand: 'border-sky-700 bg-sky-700',
}

export default function Card({ tone = 'default', className = '', children, ...props }) {
  return (
    <div className={`rounded-xl border ${TONES[tone]} ${className}`} {...props}>
      {children}
    </div>
  )
}