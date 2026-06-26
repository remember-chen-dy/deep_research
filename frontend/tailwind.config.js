/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      fontFamily: {
        display: ['Inter', 'system-ui', 'sans-serif'],
        body: ['Inter', 'system-ui', 'sans-serif'],
      },
      colors: {
        fresh: {
          bg: '#f0fdf4',
          surface: '#ffffff',
          subtle: '#ecfdf5',
          border: 'rgba(16,185,129,0.16)',
        },
        accent: {
          green: '#10b981',
          mint: '#34d399',
          lime: '#84cc16',
          leaf: '#22c55e',
        },
        ink: {
          primary: '#14302a',
          secondary: '#5a7268',
          muted: '#8aa89e',
        },
      },
      animation: {
        'pulse-slow': 'pulse 4s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'float': 'float 6s ease-in-out infinite',
      },
      keyframes: {
        float: {
          '0%, 100%': { transform: 'translateY(0)' },
          '50%': { transform: 'translateY(-12px)' },
        },
      },
    },
  },
  plugins: [],
}
