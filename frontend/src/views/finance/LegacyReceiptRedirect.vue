<script setup lang="ts">
/**
 * 🔁 [FIN-V2 / SyncRoom v3] ตัวแปลง "เลขที่เอกสาร" → หน้า detail ของทะเบียนเอกสาร
 *
 * 🔑 กติกา:
 *  1. แปลง URI อย่างระวัง (กันลิงก์เก่าสะกดผิดหรือ percent-encoding เสีย)
 *  2. `router.replace` ไม่ใช่ `push` — ปุ่ม back ต้องไม่วนกลับมาที่ redirect
 *  3. 404 และ 400 (รูปแบบเลขไม่ตรง) → แจ้งไม่พบเอกสารพร้อมทางกลับทะเบียน
 *     error เครือข่าย/5xx → `StateBlock` ลองใหม่
 */
import { onMounted, ref } from 'vue';
import { RouterLink, useRoute, useRouter } from 'vue-router';

import PageIntro from '@/components/ui/PageIntro.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';

import { FinanceService } from '@/services/finance';
import { apiStatus } from '@/services/api';
import { useAuthStore } from '@/stores/auth';
import { createLatestGuard } from '@/utils/latest';

const route = useRoute();
const router = useRouter();
const authStore = useAuthStore();

const isLoading = ref(true);
const hasError = ref(false);
const notFound = ref(false);
const requestedNo = ref('');

const guard = createLatestGuard();

const readParam = (): string => {
  const raw = route.params.docNo ?? route.params.receiptNo;
  const value = (Array.isArray(raw) ? (raw[0] ?? '') : (raw ?? '')).trim();
  if (!value) return '';
  try {
    return decodeURIComponent(value).trim();
  } catch {
    return value;
  }
};

const load = async () => {
  const docNo = readParam();
  requestedNo.value = docNo;
  if (!docNo) {
    isLoading.value = false;
    notFound.value = true;
    hasError.value = false;
    return;
  }

  const token = guard.begin();
  isLoading.value = true;
  hasError.value = false;
  notFound.value = false;
  try {
    const roomId = authStore.currentRoomId;
    if (!roomId) throw new Error('ไม่พบห้องปัจจุบัน');
    const doc = await FinanceService.resolveDocumentByNo(roomId, docNo);
    if (!guard.isCurrent(token)) return;
    await router.replace({
      name: 'finance-document-detail',
      params: { docType: doc.doc_type, docId: String(doc.doc_id) },
    });
  } catch (error: unknown) {
    if (!guard.isCurrent(token)) return;
    const status = apiStatus(error);
    if (status === 404 || status === 400) notFound.value = true;
    else hasError.value = true;
  } finally {
    if (guard.isCurrent(token)) isLoading.value = false;
  }
};

onMounted(() => {
  void load();
});
</script>

<template>
  <div class="space-y-4">
    <PageIntro
      title="ค้นหาเอกสารจากเลขที่"
      :description="requestedNo ? `กำลังเปิดเอกสารเลขที่ ${requestedNo}` : 'ตรวจสอบเลขที่เอกสารในทะเบียนของห้อง'"
    >
      <template #actions>
        <RouterLink to="/finance/documents" class="btn-soft-ui">
          <SrIcon name="arrow-left" :size="17" />
          <span>ทะเบียนเอกสาร</span>
        </RouterLink>
      </template>
    </PageIntro>

    <SkeletonRows v-if="isLoading" :rows="2" height="h-20" />

    <StateBlock
      v-else-if="notFound"
      variant="empty"
      icon="bi-file-earmark-x"
      title="ไม่พบเอกสารเลขที่นี้"
      :hint="
        requestedNo
          ? `ไม่พบเอกสาร ${requestedNo} ในทะเบียนของห้องนี้ — อาจพิมพ์เลขผิด รูปแบบไม่ถูกต้อง หรืออยู่ในห้องอื่น`
          : 'ไม่ได้ระบุเลขที่เอกสาร — กลับไปค้นหาในทะเบียนเอกสาร'
      "
    >
      <RouterLink to="/finance/documents" class="btn-primary mt-2">
        <SrIcon name="doc" :size="18" />
        <span>เปิดทะเบียนเอกสาร</span>
      </RouterLink>
    </StateBlock>

    <StateBlock
      v-else-if="hasError"
      variant="error"
      title="โหลดข้อมูลไม่สำเร็จ"
      @retry="load"
    />
  </div>
</template>
