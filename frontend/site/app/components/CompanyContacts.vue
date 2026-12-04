<script setup lang="ts">
import { companyContact } from '~/utils/companyContact'
const { t } = useLocale()
defineProps<{ compact?: boolean }>()
</script>
<template>
  <dl class="company-contacts" :class="{ compact }">
    <div><dt>WhatsApp</dt><dd><a :href="companyContact.whatsappUrl" target="_blank" rel="noopener noreferrer">{{ companyContact.whatsapp }}</a></dd></div>
    <div><dt>{{ t('微信','WeChat') }}</dt><dd><span>{{ companyContact.wechat }}</span><small v-if="!compact">{{ t('搜索微信号添加','Search this ID in WeChat') }}</small></dd></div>
    <div><dt>{{ t('电子邮箱','Email') }}</dt><dd><a :href="'mailto:' + companyContact.email">{{ companyContact.email }}</a></dd></div>
  </dl>
</template>
<style scoped>
.company-contacts{margin:18px 0 30px;padding:0;border-top:1px solid var(--line)}
.company-contacts>div{padding:14px 0;border-bottom:1px solid var(--line)}
.company-contacts dt{font-size:.75rem;color:var(--muted);line-height:1.5;margin-bottom:4px}
.company-contacts dd{margin:0;font-size:1rem;line-height:1.65;overflow-wrap:anywhere}
.company-contacts a{display:inline-block;color:var(--ink);text-decoration:underline;text-decoration-color:#b9272d55;text-underline-offset:4px}
.company-contacts a:hover{color:var(--red)}
.company-contacts small{display:block;font-size:.73rem;color:var(--muted);margin-top:3px}
.company-contacts.compact{margin:18px 0;border:0}
.company-contacts.compact>div{border:0;padding:0;margin-top:12px}
.company-contacts.compact dt{color:#a5b3bb;font-size:.72rem;margin-bottom:2px}
.company-contacts.compact dd{font-size:.87rem}
.company-contacts.compact a{color:#dce3e6;text-decoration-color:#70838a}
.company-contacts.compact a:hover{color:#fff}
</style>
