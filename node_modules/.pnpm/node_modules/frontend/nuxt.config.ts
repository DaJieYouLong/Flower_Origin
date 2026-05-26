// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  compatibilityDate: '2024-11-01',

  devtools: { enabled: true },

  app: {
    head: {
      link: [
        { rel: 'icon', type: 'image/x-icon', href: '/favicon.ico' },
      ],
    },
  },

  modules: ['@nuxtjs/tailwindcss'],

  css: ['~/assets/css/main.css'],

  runtimeConfig: {
    public: {
      /** 末尾无 `/`，见 docs/前端-技术实施要点.md §12 */
      apiBase: '',
      /** canonical / OG 站点根 URL，末尾无 `/` */
      siteUrl: 'http://localhost:3000',
    },
  },

  routeRules: {
    '/': { prerender: true },
    '/browse/**': { prerender: true },
    '/legal/**': { prerender: true },
    '/p/**': { swr: 300 },
    '/me/**': { ssr: false },
    '/admin/**': { ssr: false },
    '/login': { ssr: false },
    '/register': { ssr: false },
    '/auth/**': { ssr: false },
  },

  typescript: {
    strict: true,
  },
})
