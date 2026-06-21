/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'ui-monospace', 'SFMono-Regular', 'monospace'],
      },
      colors: {
        ink: {
          950: '#0a0a0a',
          900: '#111111',
          800: '#1a1a1a',
          700: '#262626',
        },
      },
      keyframes: {
        'dot-pulse': {
          '0%, 80%, 100%': { opacity: '0.25', transform: 'scale(0.9)' },
          '40%': { opacity: '1', transform: 'scale(1)' },
        },
      },
      animation: {
        'dot-pulse': 'dot-pulse 1.4s ease-in-out infinite',
      },
    },
  },
  plugins: [],
}
