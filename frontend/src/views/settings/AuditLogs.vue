<script setup lang="ts">
/**
 * 🔍 บันทึกกิจกรรม / ประวัติการแก้ไขของห้อง — SyncRoom v3
 *
 * - จำกัดเฉพาะผู้มี VIEW_AUDIT_LOGS (backend ตอบ 403 อีกชั้น)
 * - คงแผงตัวกรองไว้ตลอดและ debounce คำค้น + seq guard ⇒ พิมพ์ค้นหาต่อเนื่องโฟกัสไม่หลุด
 * - รายละเอียดเชิงเทคนิค (IP / User-Agent / old–new JSON) ซ่อนใต้ <details> เฉพาะรายการ
 */
import { computed, onBeforeUnmount, onMounted, reactive, ref } from 'vue';
import { RouterLink } from 'vue-router';
import PageIntro from '@/components/ui/PageIntro.vue';
import AppEmptyState from '@/components/ui/AppEmptyState.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import StateBlock from '@/components/ui/StateBlock.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import { AuditService } from '@/services/audit';
import { useAuthStore } from '@/stores/auth';
import { formatThaiDateTime } from '@/utils/datetime';
import type { AuditLogItem, AuditLogOptions, AuditLogPage } from '@/types/audit';

const authStore = useAuthStore();
const roomId = authStore.currentRoomId ?? 0;

const canView = computed(() => authStore.hasPermission('VIEW_AUDIT_LOGS'));

const messageOf = (err: unknown): string =>
  err instanceof Error && err.message ? err.message : 'เกิดข้อผิดพลาดจากระบบ';

const filters = reactive({
  date_from: '',
  date_to: '',
  service_name: '',
  action: '',
  status: '',
  q: '',
});

const hasActiveFilters = computed(() =>
  Object.values(filters).some((value) => value.trim() !== ''),
);

const page = ref<AuditLogPage | null>(null);
const items = ref<AuditLogItem[]>([]);
const isLoading = ref(true);
const isLoadingMore = ref(false);
const loadError = ref<string | null>(null);
const loadMoreError = ref<string | null>(null);
const options = ref<AuditLogOptions>({ service_names: [], actions: [], statuses: [] });

let loadSeq = 0;
let searchDebounce: ReturnType<typeof setTimeout> | null = null;

const queryFor = (cursor: string | null) => ({
  date_from: filters.date_from || undefined,
  date_to: filters.date_to || undefined,
  service_name: filters.service_name || undefined,
  action: filters.action || undefined,
  status: filters.status || undefined,
  q: filters.q.trim() || undefined,
  cursor: cursor ?? undefined,
});

const resetAndLoad = async () => {
  const mySeq = ++loadSeq;
  isLoading.value = true;
  loadError.value = null;
  loadMoreError.value = null;
  try {
    const result = await AuditService.list(roomId, queryFor(null));
    if (mySeq !== loadSeq) return;
    items.value = result.items;
    page.value = result;
  } catch (err) {
    if (mySeq !== loadSeq) return;
    loadError.value = messageOf(err);
    items.value = [];
    page.value = null;
  } finally {
    if (mySeq === loadSeq) isLoading.value = false;
  }
};

const onSearchInput = () => {
  if (searchDebounce) clearTimeout(searchDebounce);
  searchDebounce = setTimeout(() => {
    searchDebounce = null;
    void resetAndLoad();
  }, 300);
};

const onSearchEnter = () => {
  if (searchDebounce) {
    clearTimeout(searchDebounce);
    searchDebounce = null;
  }
  void resetAndLoad();
};

const loadMore = async () => {
  const cursor = page.value?.next_cursor;
  if (!cursor || isLoadingMore.value) return;

  const mySeq = loadSeq;
  isLoadingMore.value = true;
  loadMoreError.value = null;
  try {
    const result = await AuditService.list(roomId, queryFor(cursor));
    if (mySeq !== loadSeq) return;
    items.value = [...items.value, ...result.items];
    page.value = result;
  } catch (err) {
    if (mySeq === loadSeq) loadMoreError.value = messageOf(err);
  } finally {
    if (mySeq === loadSeq) isLoadingMore.value = false;
  }
};

const clearFilters = () => {
  if (searchDebounce) {
    clearTimeout(searchDebounce);
    searchDebounce = null;
  }
  filters.date_from = '';
  filters.date_to = '';
  filters.service_name = '';
  filters.action = '';
  filters.status = '';
  filters.q = '';
  void resetAndLoad();
};

onBeforeUnmount(() => {
  if (searchDebounce) clearTimeout(searchDebounce);
});

onMounted(async () => {
  if (!roomId) {
    isLoading.value = false;
    loadError.value = 'ยังไม่ได้เลือกห้องเรียน';
    return;
  }
  if (!canView.value) {
    isLoading.value = false;
    return;
  }
  void AuditService.options(roomId)
    .then((result) => {
      options.value = result;
    })
    .catch(() => {
      // ปล่อยว่าง — ยังกรองด้วยคำค้น/วันที่ได้
    });
  await resetAndLoad();
});

const actorLabel = (item: AuditLogItem): string => item.actor_name || item.actor_identifier;
const actorDetail = (item: AuditLogItem): string | null =>
  item.actor_name ? item.actor_identifier : null;
const isFailure = (item: AuditLogItem): boolean => item.status === 'failed';

const prettyJson = (value: unknown): string => {
  if (value === null || value === undefined) return '—';
  try {
    const text = JSON.stringify(value, null, 2);
    return text.length > 2000 ? `${text.slice(0, 2000)}\n… (ตัดเพื่อแสดงผล)` : text;
  } catch {
    return String(value);
  }
};
</script>

<template>
  <div class="space-y-4 sm:space-y-5">
    <PageIntro
      title="ประวัติการแก้ไข"
      description="ตรวจย้อนว่าใครเปลี่ยนแปลงข้อมูลอะไรในห้อง เมื่อไร และจากช่องทางใด"
    />

    <StateBlock
      v-if="!canView"
      variant="error"
      icon="bi-shield-lock"
      title="คุณไม่มีสิทธิ์ดูประวัติการแก้ไข"
      hint="สิทธิ์นี้กำหนดให้ผู้ดูแล หัวหน้าห้อง รองหัวหน้า และเลขานุการของห้อง (VIEW_AUDIT_LOGS)"
    >
      <RouterLink to="/more" class="btn-soft-ui mt-1.5">กลับหน้าเพิ่มเติม</RouterLink>
    </StateBlock>

    <template v-else>
      <!-- แผงตัวกรองคงอยู่ตลอดเพื่อไม่ให้ช่องค้นหาหลุดโฟกัสขณะพิมพ์ -->
      <section class="sr-card space-y-3" aria-label="ตัวกรองประวัติการแก้ไข">
        <div class="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
          <label class="block">
            <span class="field-label">คำค้น (ผู้ทำ / endpoint / รหัส)</span>
            <input
              v-model="filters.q"
              type="search"
              placeholder="พิมพ์ชื่อผู้ทำ หรือรหัสรายการ..."
              class="field"
              @input="onSearchInput"
              @keydown.enter.prevent="onSearchEnter"
            />
          </label>
          <label class="block">
            <span class="field-label">ตั้งแต่</span>
            <input
              v-model="filters.date_from"
              type="date"
              class="field"
              @change="resetAndLoad"
            />
          </label>
          <label class="block">
            <span class="field-label">ถึง</span>
            <input
              v-model="filters.date_to"
              type="date"
              class="field"
              @change="resetAndLoad"
            />
          </label>
          <label class="block">
            <span class="field-label">บริการ</span>
            <select v-model="filters.service_name" class="field" @change="resetAndLoad">
              <option value="">ทั้งหมด</option>
              <option v-for="name in options.service_names" :key="name" :value="name">
                {{ name }}
              </option>
            </select>
          </label>
          <label class="block">
            <span class="field-label">การกระทำ</span>
            <select v-model="filters.action" class="field" @change="resetAndLoad">
              <option value="">ทั้งหมด</option>
              <option v-for="name in options.actions" :key="name" :value="name">
                {{ name }}
              </option>
            </select>
          </label>
          <label class="block">
            <span class="field-label">ผลลัพธ์</span>
            <select v-model="filters.status" class="field" @change="resetAndLoad">
              <option value="">ทั้งหมด</option>
              <option v-for="name in options.statuses" :key="name" :value="name">
                {{ name }}
              </option>
            </select>
          </label>
        </div>

        <div v-if="hasActiveFilters" class="flex justify-end">
          <button type="button" class="btn-soft-ui text-xs" @click="clearFilters">
            ล้างตัวกรอง
          </button>
        </div>
      </section>

      <SkeletonRows v-if="isLoading" :rows="4" height="h-24" />

      <StateBlock
        v-else-if="loadError"
        variant="error"
        title="โหลดประวัติการแก้ไขไม่สำเร็จ"
        :hint="loadError"
        @retry="resetAndLoad"
      />

      <AppEmptyState
        v-else-if="items.length === 0 && hasActiveFilters"
        icon="bi-funnel"
        title="ไม่พบบันทึกที่ตรงกับตัวกรอง"
        hint="ลองขยายช่วงวันที่หรือล้างตัวกรองเพื่อดูรายการทั้งหมด"
      >
        <button type="button" class="btn-soft-ui" @click="clearFilters">ล้างตัวกรอง</button>
      </AppEmptyState>

      <AppEmptyState
        v-else-if="items.length === 0"
        icon="bi-journal-text"
        title="ยังไม่มีประวัติการแก้ไขในห้องนี้"
        hint="บันทึกจะเริ่มมีเมื่อสมาชิกสร้างหรือแก้ไขข้อมูลผ่านระบบ"
      />

      <template v-else>
        <ul class="space-y-3">
          <li v-for="item in items" :key="item.id" class="sr-card space-y-2 !p-4 sm:!p-5">
            <div class="flex flex-wrap items-start justify-between gap-2">
              <div class="min-w-0 flex-1">
                <p class="flex flex-wrap items-center gap-1.5 text-sm font-bold text-ink-1">
                  <span class="break-words">{{ actorLabel(item) }}</span>
                  <span class="sr-tag">{{ item.action }}</span>
                  <span v-if="isFailure(item)" class="sr-tag danger">ล้มเหลว</span>
                </p>
                <p class="mt-0.5 break-words text-xs text-ink-3">
                  {{ item.service_name }}
                  <template v-if="item.entity_type">
                    · {{ item.entity_type }}
                    <template v-if="item.entity_id">#{{ item.entity_id }}</template>
                  </template>
                  <template v-if="item.endpoint_or_command">
                    · {{ item.endpoint_or_command }}
                  </template>
                </p>
              </div>
              <time class="num shrink-0 text-xs text-ink-3" :datetime="item.created_at">
                {{ formatThaiDateTime(item.created_at) }}
              </time>
            </div>

            <p v-if="actorDetail(item)" class="text-xs text-ink-3">
              {{ actorDetail(item) }} · {{ item.client_source }}
            </p>

            <p
              v-if="item.error_detail"
              class="rounded-control border border-danger-200 bg-danger-50 px-3 py-2 text-xs text-danger-700"
            >
              {{ item.error_detail }}
            </p>

            <details class="pt-1">
              <summary class="inline-flex min-h-11 cursor-pointer items-center gap-1.5 text-xs font-bold text-brand">
                <SrIcon name="info" :size="15" />
                <span>ดูรายละเอียดทางเทคนิค</span>
              </summary>
              <dl class="mt-2 space-y-1 text-xs text-ink-2">
                <div v-if="item.ip_address" class="flex gap-2">
                  <dt class="w-24 shrink-0 text-ink-3">IP</dt>
                  <dd class="break-all font-mono">{{ item.ip_address }}</dd>
                </div>
                <div v-if="item.user_agent" class="flex gap-2">
                  <dt class="w-24 shrink-0 text-ink-3">อุปกรณ์</dt>
                  <dd class="break-all">{{ item.user_agent }}</dd>
                </div>
                <div v-if="item.execution_time_ms !== null" class="flex gap-2">
                  <dt class="w-24 shrink-0 text-ink-3">เวลาทำงาน</dt>
                  <dd class="num">{{ item.execution_time_ms }} ms</dd>
                </div>
              </dl>
              <div
                v-if="item.old_values !== null || item.new_values !== null"
                class="mt-2 grid grid-cols-1 gap-2 sm:grid-cols-2"
              >
                <div v-if="item.old_values !== null">
                  <p class="text-xs font-bold text-ink-3">ก่อนแก้</p>
                  <pre
                    class="mt-1 max-h-56 overflow-auto rounded-control border border-line bg-canvas p-2.5 text-xs leading-relaxed"
                    v-text="prettyJson(item.old_values)"
                  ></pre>
                </div>
                <div v-if="item.new_values !== null">
                  <p class="text-xs font-bold text-ink-3">หลังแก้</p>
                  <pre
                    class="mt-1 max-h-56 overflow-auto rounded-control border border-line bg-canvas p-2.5 text-xs leading-relaxed"
                    v-text="prettyJson(item.new_values)"
                  ></pre>
                </div>
              </div>
            </details>
          </li>
        </ul>

        <StateBlock
          v-if="loadMoreError"
          variant="error"
          title="โหลดหน้าถัดไปไม่สำเร็จ"
          :hint="loadMoreError"
          @retry="loadMore"
        />

        <div v-if="page?.has_more" class="flex justify-center">
          <button
            type="button"
            class="btn-soft-ui"
            :disabled="isLoadingMore"
            @click="loadMore"
          >
            {{ isLoadingMore ? 'กำลังโหลด...' : 'โหลดเพิ่ม' }}
          </button>
        </div>
        <p v-else class="text-center text-xs text-ink-3">แสดงครบทั้งหมดแล้ว</p>
      </template>
    </template>
  </div>
</template>
