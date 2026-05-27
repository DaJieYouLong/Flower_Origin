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
    /** 与 backend PURGE_WEBHOOK_SECRET 一致；通过 NUXT_PURGE_SECRET 注入 */
    purgeSecret: '',
    public: {
      /** 末尾无 `/`，见 docs/前端-技术实施要点.md §12 */
      apiBase: '',
      /** canonical / OG 站点根 URL，末尾无 `/` */
      siteUrl: 'http://localhost:3000',
      /** staging 等环境可设为 true，robots.txt 全站 Disallow */
      robotsNoindex: false,
    },
  },

  routeRules: {
    '/': { prerender: true },
    '/browse/**': { prerender: true },
    '/legal/**': { prerender: true },
    '/robots.txt': { prerender: true },
    '/sitemap.xml': { prerender: true },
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
