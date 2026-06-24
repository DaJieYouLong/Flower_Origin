// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  compatibilityDate: '2024-11-01',

  devtools: { enabled: true },

  app: {
    head: {
      /** 避免 Chrome 等自动翻译把文本包进 <font>，导致 hydration node mismatch */
      htmlAttrs: {
        translate: 'no',
      },
      link: [
        { rel: 'icon', type: 'image/x-icon', href: '/favicon.ico' },
      ],
    },
    pageTransition: {
      name: 'page-fade',
      mode: 'default',
    },
  },

  modules: ['@nuxtjs/tailwindcss'],

  css: ['~/assets/css/main.css'],

  runtimeConfig: {
    /** 与 backend PURGE_WEBHOOK_SECRET 一致；通过 NUXT_PURGE_SECRET 注入 */
    purgeSecret: '',
    public: {
      /** 末尾无 `/`，见 docs/frontend/前端-技术实施要点.md §12 */
      apiBase: '',
      /** canonical / OG 站点根 URL，末尾无 `/` */
      siteUrl: 'http://localhost:3000',
      /** staging 等环境可设为 true，robots.txt 全站 Disallow */
      robotsNoindex: false,
    },
  },

  routeRules: {
    '/': { prerender: true },
    /** browse 列表依赖 query + API，SWR 缓存易导致 hydration 与 payload 不一致 */
    '/browse/**': { swr: false },
    '/legal/**': { prerender: true },
    '/robots.txt': { prerender: true },
    '/sitemap.xml': { prerender: true },
    /** 需登录投稿页：勿走 /p/** 的 SWR payload，避免 _payload.json 返回 HTML */
    '/p/**/contribute': { ssr: false },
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
