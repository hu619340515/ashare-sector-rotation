/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        primary: '#1890ff',
        success: '#52c41a',
        warning: '#faad14',
        error: '#f5222d',
        dark: {
          900: '#0f1419',
          800: '#1a1f2e',
          700: '#262b3d',
          600: '#343a4d'
        },
        sector: {
          livestock: '#52c41a',
          realestate: '#faad14',
          tech: '#1890ff',
          medical: '#f5222d',
          energy: '#722ed1'
        }
      },
      fontFamily: {
        mono: ['JetBrains Mono', 'monospace'],
        sans: ['Inter', 'system-ui', 'sans-serif']
      }
    }
  },
  plugins: []
}