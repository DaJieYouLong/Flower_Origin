export default defineNuxtPlugin((nuxtApp) => {
  nuxtApp.hook('app:mounted', () => {
    const { ensureAuth } = useAuth()
    void ensureAuth()
  })
})
