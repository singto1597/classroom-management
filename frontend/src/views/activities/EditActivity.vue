<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { ActivityService } from '@/services/activity'
import type { Activity } from '@/types/activity'
import ActivityForm from '@/components/activities/ActivityForm.vue'
import PageIntro from '@/components/ui/PageIntro.vue'
import StateBlock from '@/components/ui/StateBlock.vue'
import SkeletonRows from '@/components/ui/SkeletonRows.vue'
import SrIcon from '@/components/syncroom/SrIcon.vue'
import { usePageTitle } from '@/composables/usePageTitle'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const currentRoomId = authStore.currentRoomId!
const activityId = Number(route.params.id)
const canManage = computed(() => authStore.hasPermission('MANAGE_ACTIVITIES'))

const isLoading = ref(canManage.value)
const loadError = ref('')
const activity = ref<Activity | null>(null)
const pageTitle = ref<string | null>(null)
usePageTitle(pageTitle)

const load = async () => {
  if (!canManage.value) {
    isLoading.value = false
    return
  }
  isLoading.value = true
  loadError.value = ''
  try {
    activity.value = await ActivityService.getActivity(currentRoomId, activityId)
    pageTitle.value = `แก้ไข · ${activity.value.title}`
  } catch (error: unknown) {
    activity.value = null
    loadError.value = error instanceof Error ? error.message : 'ไม่พบกิจกรรมหรือโหลดข้อมูลไม่สำเร็จ'
  } finally {
    isLoading.value = false
  }
}

onMounted(load)
</script>

<template>
  <div class="space-y-4 sm:space-y-5">
    <template v-if="!canManage">
      <PageIntro title="แก้ไขกิจกรรม" description="แก้ไขข้อมูลและผู้เข้าร่วมกิจกรรม" />
      <StateBlock
        variant="error"
        icon="bi-shield-lock"
        title="คุณไม่มีสิทธิ์แก้ไขกิจกรรม"
        hint="ต้องมีสิทธิ์จัดการกิจกรรม (MANAGE_ACTIVITIES) — ติดต่อผู้ดูแลห้องหากจำเป็น"
      >
        <router-link :to="`/activities/${activityId}`" class="btn-soft-ui mt-2">
          <SrIcon name="arrow-left" :size="16" />
          <span>กลับหน้ารายละเอียดกิจกรรม</span>
        </router-link>
      </StateBlock>
    </template>
    <SkeletonRows v-else-if="isLoading" :rows="4" height="h-24" />
    <ActivityForm
      v-else-if="activity"
      mode="edit"
      :initial-activity="activity"
      @saved="(id: number) => router.push(`/activities/${id || activityId}`)"
    />
    <StateBlock
      v-else
      variant="error"
      title="โหลดข้อมูลกิจกรรมไม่สำเร็จ"
      :hint="loadError || 'ตรวจการเชื่อมต่อแล้วลองใหม่อีกครั้ง'"
      @retry="load"
    >
      <router-link to="/activities" class="btn-soft-ui mt-2">
        <SrIcon name="arrow-left" :size="16" />
        <span>กลับรายการกิจกรรม</span>
      </router-link>
    </StateBlock>
  </div>
</template>
