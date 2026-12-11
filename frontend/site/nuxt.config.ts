export default defineNuxtConfig({
  compatibilityDate: '2026-11-26',
  devtools: { enabled: false },
  css: ['~/assets/main.css', '~/assets/locales.css'],
  runtimeConfig: {
    apiBase: 'http://127.0.0.1:8081',
    public: { siteUrl: 'http://127.0.0.1:3000', indexable: false }
  },
  // Russian is the only language of this branch, so the home page is served at "/" with no redirect to a locale path.
  app: { head: { title: 'HUAMEILUN · Изделия из листового металла', meta: [{ name: 'theme-color', content: '#b9272d' }] } },
  typescript: { strict: true },
  nitro: { preset: 'node-server' }
})
