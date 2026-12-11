<script setup lang="ts">
const { locale, t, link } = useLocale()
const route = useRoute()
const showInquiryForm = computed(() => locale.value !== 'ru')
usePageSeo(t('项目询盘','Project enquiry'),t('提交钣金产品的应用场景、尺寸与加工需求。','Share the application, dimensions and manufacturing requirements for your sheet metal project.'))
const form = reactive({ name: '', email: '', company: '', product: String(route.query.product || '').slice(0,200), message: '', consent: false, website: '' })
const busy = ref(false)
const failure = ref('')
const receipt = ref('')
let requestId = ''
let submittedPayload = ''
async function submit() {
  if (!showInquiryForm.value || busy.value) return
  busy.value = true; failure.value = ''
  const payload = JSON.stringify({ ...form, locale: locale.value })
  if (payload !== submittedPayload) { requestId = crypto.randomUUID(); submittedPayload = payload }
  try {
    const result = await $fetch<{ receipt: string }>('/api/public/inquiries', { method: 'POST', body: { ...form, locale: locale.value, requestId }, retry: 0 })
    receipt.value = result.receipt
  } catch {
    failure.value = t('提交未完成，请稍后重试。您填写的内容已保留。','Your enquiry could not be submitted. Please try again shortly. Your entries have been kept.')
  } finally { busy.value = false }
}
</script>
<template><section class="page-intro"><div class="container"><p class="eyebrow">HUAMEILUN / {{ t('联系我们','CONTACT') }}</p><h1>{{ t('从一个需求，开始合作','Your project starts here.') }}</h1><p>{{ t('告诉我们您的想法，我们一起明确产品与制造需求。','Tell us what you have in mind. Let’s define your product and manufacturing requirements.') }}</p></div></section><section v-if="!showInquiryForm" class="container section direct-contact-grid"><div><h2>{{ t('联系华美伦','Contact HUAMEILUN') }}</h2><CompanyContacts/></div><CompanyLocation/></section><section v-else class="container section contact-grid"><aside><h2>{{ t('联系华美伦','Contact HUAMEILUN') }}</h2><CompanyContacts/><CompanyLocation/><div class="contact-note"><strong>{{ t('私密项目询盘','Private project enquiry') }}</strong><p>{{ t('内容将保存至华美伦询盘后台，仅供授权员工查看。此表单不会自动发送邮件。','Your enquiry is saved to HUAMEILUN’s enquiry system for authorized staff. This form does not send an automatic email.') }}</p></div></aside><div><div v-if="receipt" class="success-box" role="status"><h2>{{ t('询盘已保存','Your enquiry has been saved') }}</h2><p>{{ t('我们已收到您的需求，可由授权员工在后台查看。','Your requirements are available to authorized staff in our enquiry system.') }}</p><p>{{ t('查询编号','Reference') }}: <code>{{ receipt }}</code></p><NuxtLink class="button dark" :to="link('/products')">{{ t('继续浏览产品','Continue exploring') }}</NuxtLink></div><form v-else class="inquiry-form" @submit.prevent="submit"><div class="form-row"><label>{{ t('称呼 *','Name *') }}<input v-model="form.name" required maxlength="80" autocomplete="name"/></label><label>{{ t('电子邮箱 *','Email *') }}<input v-model="form.email" type="email" required maxlength="254" autocomplete="email"/></label></div><div class="form-row"><label>{{ t('公司名称','Company') }}<input v-model="form.company" maxlength="160" autocomplete="organization"/></label><label>{{ t('意向产品','Product of interest') }}<input v-model="form.product" maxlength="200"/></label></div><label>{{ t('项目需求 *','Project requirements *') }}<textarea v-model="form.message" required minlength="10" maxlength="5000" rows="7" :placeholder="t('请描述用途、材质、尺寸和预计数量（至少10个字符）。','Describe the application, materials, dimensions and expected quantity (at least 10 characters).')"></textarea></label><div class="honeypot" aria-hidden="true"><label>Website<input v-model="form.website" tabindex="-1" autocomplete="off"/></label></div><label class="checkbox"><input v-model="form.consent" type="checkbox" required/><span>{{ t('我同意为处理本次询盘保存所填写的信息，并已阅读','I agree to the storage of my information to process this enquiry and have read the') }} <NuxtLink :to="link('/privacy')">{{ t('隐私说明','privacy notice') }}</NuxtLink>.</span></label><p v-if="failure" class="error-message" role="alert">{{ failure }}</p><button class="button" :disabled="busy" type="submit">{{ busy ? t('正在提交…','Submitting…') : t('提交项目询盘','Submit enquiry') }}</button></form></div></section></template>

<style scoped>
.direct-contact-grid{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.2fr);gap:64px;align-items:start}
.direct-contact-grid :deep(h2){font-size:1.75rem}
.direct-contact-grid :deep(.company-location){margin-top:0}
@media(max-width:800px){.direct-contact-grid{grid-template-columns:1fr;gap:28px}}
</style>
