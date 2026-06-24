import { resolvePageTransitionProps } from '~/utils/pageTransition'

function clearStaleTransitionState() {
  const nuxtApp = useNuxtApp()
  nuxtApp['~transitionFinish']?.()
  delete nuxtApp['~transitionFinish']
  delete nuxtApp['~transitionPromise']
}

export default defineNuxtRouteMiddleware((to, from) => {
  if (import.meta.server)
    return

  if (!from?.path) {
    to.meta.pageTransition = false
    return
  }

  const transition = resolvePageTransitionProps(from, to)
  if (!transition) {
    clearStaleTransitionState()
    to.meta.pageTransition = false
    return
  }

  to.meta.pageTransition = transition
})