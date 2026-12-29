/** @type {import('tailwindcss').Config} */
import colors from 'tailwindcss/colors'

// ═══════════════════════════════════════════════════════════════════════════
// 🎨 ตารางสีของ SYNCROOM v3 — สีหลัก #BA203B · พื้นอ่อน #FCECEF · โฟกัส #477CB4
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
          DEFAULT: '#BA203B',
          strong: '#981831',
          tint: '#FCECEF',
          50: '#FCECEF',
          100: '#FBDFE5',
          200: '#EFBDC7',
          300: '#E697A7',
          400: '#D6667D',
          500: '#C93B56',
          600: '#BA203B',
          700: '#BA203B',
          800: '#981831',
          900: '#77192C',
          950: '#4A0C19',
        },
        canvas: '#F6F7FA',
        surface: '#FFFFFF',
        line: '#E6E8EE',
        paper: '#F6F7FA',
        ink: {
          DEFAULT: '#202432',
          1: '#202432',
          2: '#525969',
          3: '#636A7A',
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
