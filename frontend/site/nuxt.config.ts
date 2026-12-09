export default defineNuxtConfig({
  compatibilityDate: '2026-11-26',
  devtools: { enabled: false },
  css: ['~/assets/main.css', '~/assets/locales.css'],
  runtimeConfig: {
    apiBase: 'http://127.0.0.1:8081',
    public: { siteUrl: 'http://127.0.0.1:3000', indexable: false }
  },
  app: { head: { title: 'HUAMEILUN · Sheet Metal Manufacturing', meta: [{ name: 'theme-color', content: '#b9272d' }] } },
  routeRules: { '/': { redirect: '/en' } },
  typescript: { strict: true },
  nitro: { preset: 'node-server' }
})
