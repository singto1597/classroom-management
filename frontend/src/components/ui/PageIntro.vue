<script setup lang="ts">
/**
 * PageIntro — แถบหัวหน้าแบบ SyncRoom v2 (.sr-title)
 *
 * แสดง `<h1>` ชื่อหน้าจาก prop `title` หรือจาก route meta / pageTitleOverride อัตโนมัติ
 * ใช้ `$route` ผ่าน instance เพื่อไม่ผูกกับ `routeLocationKey` (ปลอดภัยกับ unit test mock)
 */
import { computed, getCurrentInstance } from 'vue';
import { pageTitleOverride } from '@/composables/usePageTitle';

const props = withDefaults(
  defineProps<{
    title?: string;
    description?: string;
    hideTitle?: boolean;
  }>(),
  {
    title: '',
    description: '',
    hideTitle: false,
  },
);

const instance = getCurrentInstance();

const resolvedTitle = computed(() => {
  if (props.hideTitle) return '';
  if (props.title) return props.title;
  if (pageTitleOverride.value) return pageTitleOverride.value;
  const route = instance?.proxy?.$route as { meta?: { title?: string } } | undefined;
  return route?.meta?.title ?? '';
});
</script>

<template>
  <header
    v-if="resolvedTitle || description || $slots.actions"
    class="sr-title"
  >
    <div class="min-w-0 flex-1">
      <h1 v-if="resolvedTitle">{{ resolvedTitle }}</h1>
      <p v-if="description" class="mt-1 max-w-2xl text-sm leading-relaxed text-ink-3">
        {{ description }}
      </p>
    </div>

    <div v-if="$slots.actions" class="flex flex-wrap items-center gap-2 sm:shrink-0">
      <slot name="actions" />
    </div>
  </header>
</template>
