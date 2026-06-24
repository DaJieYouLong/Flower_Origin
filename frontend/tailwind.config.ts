import type { Config } from 'tailwindcss'

/**
 * UI token 对齐 docs/frontend/UI-基调与技术选型.md §2（语义映射）
 */
export default {
  content: [
    './app/**/*.{vue,js,ts}',
    './components/**/*.{vue,js,ts}',
    './layouts/**/*.vue',
    './pages/**/*.{vue,js,ts}',
    './plugins/**/*.{js,ts}',
    './composables/**/*.{js,ts}',
    './error.vue',
  ],
  theme: {
    extend: {
      keyframes: {
        /** 首页花艺：右侧画框入场 */
        'home-cover-enter': {
          '0%': {
            opacity: '0',
            transform: 'translate3d(calc(min(28px,4vw)), 32px, 0) scale(0.986)',
          },
          '100%': { opacity: '1', transform: 'translate3d(0,0,0) scale(1)' },
        },
        /** 首页花艺 / Hero：正文与标题轻抬入场 */
        'home-rise-soft': {
          '0%': { opacity: '0.78', transform: 'translateY(22px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        /** 滚动提示：箭头轻摆（仅 motion-safe） */
        'home-bob-y': {
          '0%, 100%': { transform: 'translateY(0)' },
          '50%': { transform: 'translateY(6px)' },
        },
      },
      animation: {
        'home-cover-enter': 'home-cover-enter 0.85s cubic-bezier(0.22, 1, 0.36, 1) both',
        'home-rise-soft': 'home-rise-soft 0.7s cubic-bezier(0.22, 1, 0.36, 1) both',
        'home-bob-y': 'home-bob-y 2.6s ease-in-out infinite',
      },
      colors: {
        surface: {
          base: 'rgb(var(--color-surface-base) / <alpha-value>)',
          elevated: 'rgb(var(--color-surface-elevated) / <alpha-value>)',
        },
        primary: {
          DEFAULT: 'rgb(var(--color-primary) / <alpha-value>)',
          muted: 'rgb(var(--color-primary-muted) / <alpha-value>)',
        },
        ink: {
          DEFAULT: 'rgb(var(--color-text-primary) / <alpha-value>)',
          muted: 'rgb(var(--color-text-muted) / <alpha-value>)',
        },
        edge: 'rgb(var(--color-border-subtle) / <alpha-value>)',
        danger: 'rgb(var(--color-danger) / <alpha-value>)',
        accent: {
          warm: 'rgb(var(--color-accent-warm) / <alpha-value>)',
        },
      },
    },
  },
  plugins: [],
} satisfies Config
