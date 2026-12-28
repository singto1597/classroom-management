/** @type {import('tailwindcss').Config} */
import colors from 'tailwindcss/colors'

// ═══════════════════════════════════════════════════════════════════════════
// 🎨 ตารางสีของ SYNCROOM v2 — ธีมสีน้ำเงินเดิมของระบบ (#1D4ED8) + โครงสร้างพรีวิว
// ═══════════════════════════════════════════════════════════════════════════
export default {
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: ['"Noto Sans Thai"', 'system-ui', 'sans-serif'],
        display: ['"Anuphan"', '"Noto Sans Thai"', 'system-ui', 'sans-serif'],
      },
      colors: {
        brand: {
          DEFAULT: '#1D4ED8',
          strong: '#1E40AF',
          tint: '#EFF6FF',
          50: '#EFF6FF',
          100: '#DBEAFE',
          200: '#BFDBFE',
          300: '#93C5FD',
          400: '#60A5FA',
          500: '#3B82F6',
          600: '#2563EB',
          700: '#1D4ED8',
          800: '#1E40AF',
          900: '#1E3A8A',
          950: '#172554',
        },
        canvas: '#F6F7FA',
        surface: '#FFFFFF',
        line: '#E6E8EE',
        paper: '#F6F7FA',
        ink: {
          DEFAULT: '#202432',
          1: '#202432',
          2: '#525969',
          3: '#686E7E',
        },
        ok: colors.emerald,
        warn: colors.amber,
        danger: colors.red,
        info: colors.sky,
      },
      borderRadius: {
        card: '20px',
        control: '12px',
        sheet: '22px',
      },
      boxShadow: {
        card: '0 2px 5px rgba(44, 49, 64, 0.03)',
        fab: '0 10px 30px -10px rgb(31 35 40 / 0.35)',
        sheet: '0 26px 120px rgba(19, 29, 53, 0.22)',
      },
      fontSize: {
        caption: ['12.5px', '18px'],
        body: ['16px', '25px'],
        'title-m': ['19px', '28px'],
        'title-l': ['26px', '36px'],
      },
      maxWidth: {
        '8xl': '88rem',
      },
      transitionTimingFunction: {
        smooth: 'cubic-bezier(0.2, 0.8, 0.2, 1)',
      },
    },
  },
  plugins: [],
}
