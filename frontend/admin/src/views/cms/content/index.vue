<script setup>
import languages from "../../../../../shared/locales.json"
import { ref, reactive, computed, watch, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { categories, listContent, getContent, saveContent, deleteContent, uploadCover } from '@/api/cms'
const route = useRoute()
const kind = computed(() => ({ '/cms/products': 'product', '/cms/news': 'news', '/cms/cases': 'case' })[route.path] || route.query.kind || 'product')
const heading = computed(() => ({ product: '产品管理', news: '资讯管理', case: '技术分享管理' })[kind.value])
// The list opens in the first language of the shared list, which is the only one on this branch.
const query = reactive({ locale: languages[0].code, search: '', category: '', page: 1 })
const rows = ref([]), total = ref(0), options = ref([]), loading = ref(false), error = ref(false)
const visible = ref(false), saving = ref(false), uploading = ref(false), activeId = ref(null)
const form = ref({}), formRef = ref(), fileInput = ref(), galleryInput = ref()
let uploadTarget = 'cover'
let editorVersion = 0
const rules = {
  title: [{ required: true, message: '请填写标题', trigger: 'blur' }],
  slug: [{ required: true, pattern: /^[a-z0-9]+(?:-[a-z0-9]+)*$/, message: '仅使用小写英文、数字及连字符', trigger: 'blur' }],
  publishedAt: [{ required: true, message: '请选择发布时间', trigger: 'change' }],
  category: [{ validator: (_rule,value,done) => kind.value === 'product' && !value ? done(new Error('请选择产品分类')) : done(), trigger: 'change' }]
}
function localTime() { return new Intl.DateTimeFormat('sv-SE', { timeZone: 'Asia/Shanghai', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false }).format(new Date()) }
async function load() {
  loading.value = true; error.value = false
  try { const res = await listContent({ ...query, kind: kind.value }); rows.value = res.data.rows; total.value = res.data.total }
  catch { error.value = true } finally { loading.value = false }
}
async function edit(row) {
  const version = ++editorVersion
  activeId.value = row?.id || null
  const data = row ? (await getContent(row.id)).data : { kind: kind.value, locale: query.locale, slug: '', category: '', title: '', summary: '', body: '', cover: '', status: 'draft', publishedAt: localTime() }
  if (version !== editorVersion) return
  form.value = { ...data, gallery: data.gallery || [] }; visible.value = true
}
function closeEditor() { editorVersion++; uploading.value = false; formRef.value?.clearValidate() }
function chooseGalleryImage(index = -1) { uploadTarget = index; galleryInput.value.click() }
async function upload(event, target = 'cover') {
  const file = event.target.files?.[0]; event.target.value = ''
  if (!file) return
  if (!['image/jpeg','image/png'].includes(file.type) || file.size > 5 * 1024 * 1024) { ElMessage.error('仅支持 5MB 以内的 JPEG / PNG 图片'); return }
  const version = editorVersion
  const existing = typeof target === 'number' && target >= 0 ? form.value.gallery[target] : null
  uploading.value = true
  try {
    const payload = new FormData(); payload.append('file',file); const res = await uploadCover(payload)
    if (version !== editorVersion || !visible.value) return
    if (target === 'cover') form.value.cover = res.data.url
    else if (existing) {
      const wasCover = form.value.cover === existing.url
      Object.assign(existing, { url: res.data.url, caption: '', source: '', sourcePage: null, reference: false })
      if (wasCover) form.value.cover = res.data.url
    } else {
      form.value.gallery.push({ url: res.data.url, caption: '', source: '', sourcePage: null, reference: false })
      if (!form.value.cover) form.value.cover = res.data.url
    }
  }
  finally { if (version === editorVersion) uploading.value = false }
}
function removeImage(index) {
  const [removed] = form.value.gallery.splice(index,1)
  if (removed.url === form.value.cover) form.value.cover = form.value.gallery[0]?.url || ''
}
function moveImage(index, direction) {
  const gallery = form.value.gallery
  ;[gallery[index],gallery[index + direction]] = [gallery[index + direction],gallery[index]]
}
async function save() {
  if (uploading.value || saving.value || !await formRef.value.validate().catch(() => false)) return
  if (form.value.gallery.some(image => !image.caption.trim() || (image.reference && (!image.source.trim() || !image.sourcePage)))) { ElMessage.error('请填写每张图片的说明；参考图必须填写来源和页码'); return }
  saving.value = true
  try { await saveContent(activeId.value, { ...form.value, category: kind.value === 'product' ? form.value.category : null }); ElMessage.success('已保存'); visible.value = false; await load() }
  finally { saving.value = false }
}
async function remove(row) {
  try { await ElMessageBox.confirm(`确认删除“${row.title}”？删除后公开详情也会撤下。`, '删除内容', { type: 'warning' }); await deleteContent(row.id); ElMessage.success('已删除'); await load() } catch {}
}
const mediaUrl = path => path ? import.meta.env.VITE_APP_BASE_API + path : ''
watch(kind, () => { query.page = 1; query.category = ''; visible.value = false; load() })
onMounted(async () => { options.value = (await categories()).data; await load() })
</script>
<template><div class="app-container cms-page"><h2>{{ heading }}</h2><p class="description">本站只使用俄语；同一内容的 URL 标识即官网地址。只有已发布且发布时间已到的内容会出现在官网。</p>
  <el-form :inline="true" @submit.prevent="query.page=1;load()"><el-form-item label="语言"><el-select v-model="query.locale" style="width:130px" @change="query.page=1;load()"><el-option v-for="language in languages" :key="language.code" :label="language.label" :value="language.code"/></el-select></el-form-item><el-form-item v-if="kind === 'product'" label="分类"><el-select v-model="query.category" clearable style="width:180px" @change="query.page=1;load()"><el-option v-for="c in options" :key="c.code" :label="c.nameZh" :value="c.code"/></el-select></el-form-item><el-form-item label="搜索"><el-input v-model="query.search" placeholder="标题或摘要" maxlength="100" clearable/></el-form-item><el-form-item><el-button native-type="submit" type="primary">查询</el-button><el-button v-hasPermi="['cms:content:edit']" @click="edit()">新增内容</el-button></el-form-item></el-form>
  <el-alert v-if="error" title="加载失败，请重试" type="error" :closable="false"/>
  <el-table v-loading="loading" :data="rows"><el-table-column label="标题" prop="title" min-width="200"/><el-table-column label="语言" prop="locale" width="100"/><el-table-column label="URL 标识" prop="slug" min-width="170"/><el-table-column label="状态" width="100"><template #default="{row}"><el-tag :type="row.status === 'published' ? 'success' : 'info'">{{ row.status === 'published' ? '已发布' : '草稿' }}</el-tag></template></el-table-column><el-table-column label="发布时间（上海）" prop="publishedAt" width="180"/><el-table-column label="操作" width="160"><template #default="{row}"><el-button v-hasPermi="['cms:content:edit']" link type="primary" @click="edit(row)">编辑</el-button><el-button v-hasPermi="['cms:content:remove']" link type="danger" @click="remove(row)">删除</el-button></template></el-table-column></el-table>
  <el-pagination v-model:current-page="query.page" :page-size="12" :total="total" layout="total, prev, pager, next" style="margin-top:24px" @current-change="load"/>
  <el-dialog v-model="visible" :title="activeId ? '编辑内容' : '新增内容'" width="min(820px, 94vw)" :close-on-click-modal="false" :close-on-press-escape="!saving" :show-close="!saving" @closed="closeEditor">
    <el-form ref="formRef" :model="form" :rules="rules" label-position="top">
      <el-row :gutter="20"><el-col :span="12"><el-form-item label="语言"><el-select v-model="form.locale"><el-option v-for="language in languages" :key="language.code" :label="language.label" :value="language.code"/></el-select></el-form-item></el-col><el-col :span="12"><el-form-item label="发布状态"><el-select v-model="form.status"><el-option label="草稿（不公开）" value="draft"/><el-option label="已发布" value="published"/></el-select></el-form-item></el-col></el-row>
      <el-form-item label="标题" prop="title"><el-input v-model="form.title" maxlength="200" show-word-limit/></el-form-item>
      <el-form-item label="URL 标识（例如 outdoor-kitchens；发布后修改会改变链接）" prop="slug"><el-input v-model="form.slug" maxlength="100"/></el-form-item>
      <el-form-item v-if="kind === 'product'" label="产品分类" prop="category"><el-select v-model="form.category"><el-option v-for="c in options" :key="c.code" :label="c.nameZh" :value="c.code"/></el-select></el-form-item>
      <el-form-item label="摘要"><el-input v-model="form.summary" type="textarea" :rows="2" maxlength="600" show-word-limit/></el-form-item>
      <el-form-item label="正文（纯文本）"><el-input v-model="form.body" type="textarea" :rows="7" maxlength="20000" show-word-limit/></el-form-item>
      <el-form-item label="封面（JPEG / PNG，小于 5MB；建议 3:2，完整展示不裁切）"><input ref="fileInput" hidden type="file" accept="image/jpeg,image/png" @change="upload($event)"/><div><el-image v-if="form.cover" :src="mediaUrl(form.cover)" fit="contain" style="width:180px;height:120px;display:block;margin-bottom:10px"/><el-button v-hasPermi="['cms:media:upload']" :loading="uploading" :disabled="saving" @click="fileInput.click()">上传封面</el-button><el-button v-if="form.cover" :disabled="uploading || saving" @click="form.cover=''">移除封面</el-button><p class="description">参考图请通过下方相册添加、填写来源，再设为封面。</p></div></el-form-item>
      <el-form-item label="图片相册（最多 12 张；说明和来源随当前语言保存）">
        <div class="gallery-editor"><input ref="galleryInput" hidden type="file" accept="image/jpeg,image/png" @change="upload($event, uploadTarget)"/>
          <div v-for="(image,index) in form.gallery" :key="image.url" class="gallery-item">
            <el-image :src="mediaUrl(image.url)" fit="contain" class="gallery-preview"/>
            <div class="gallery-fields">
              <el-input v-model="image.caption" placeholder="图片说明（必填，使用当前内容语言）" maxlength="300" :disabled="uploading || saving"/>
              <el-checkbox v-model="image.reference" :disabled="uploading || saving">产品参考图（前台显示参考声明）</el-checkbox>
              <el-input v-model="image.source" placeholder="来源：手册或摄影者名称" maxlength="300" :disabled="uploading || saving"/>
              <div class="gallery-actions"><span>PDF 页码</span><el-input-number v-model="image.sourcePage" :min="1" :max="10000" :precision="0" controls-position="right" :disabled="uploading || saving"/></div>
              <div class="gallery-actions"><el-button :disabled="uploading || saving || form.cover === image.url" @click="form.cover=image.url">{{ form.cover === image.url ? '当前封面' : '设为封面' }}</el-button><el-button v-hasPermi="['cms:media:upload']" :disabled="uploading || saving" @click="chooseGalleryImage(index)">替换图片</el-button><el-button :disabled="uploading || saving || index===0" @click="moveImage(index,-1)">上移</el-button><el-button :disabled="uploading || saving || index===form.gallery.length-1" @click="moveImage(index,1)">下移</el-button><el-button type="danger" :disabled="uploading || saving" @click="removeImage(index)">移除</el-button></div>
            </div>
          </div>
          <el-button v-hasPermi="['cms:media:upload']" :loading="uploading" :disabled="saving || form.gallery.length >= 12" @click="chooseGalleryImage()">添加相册图片</el-button>
          <p class="description">原图比例完整展示；缩略图 3:2。替换图片后请重新填写说明与来源。</p>
        </div>
      </el-form-item>
      <el-form-item label="发布时间（Asia/Shanghai；列表按此时间倒序）" prop="publishedAt"><el-date-picker v-model="form.publishedAt" type="datetime" value-format="YYYY-MM-DD HH:mm:ss"/></el-form-item>
    </el-form><template #footer><el-button :disabled="saving" @click="visible=false">取消</el-button><el-button type="primary" :loading="saving" :disabled="uploading" @click="save">保存</el-button></template>
  </el-dialog>
</div></template>
<style scoped>.cms-page h2{margin-top:0}.description{color:#606266;line-height:1.7;margin-bottom:25px}.gallery-editor{width:100%}.gallery-item{display:flex;gap:16px;border:1px solid #dcdfe6;padding:14px;margin-bottom:14px}.gallery-preview{width:140px;height:110px;flex-shrink:0;background:#f4f5f5}.gallery-fields{flex:1;min-width:0}.gallery-actions{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-top:10px}.gallery-actions .el-button{margin:0}@media(max-width:600px){.gallery-item{flex-direction:column}}</style>
