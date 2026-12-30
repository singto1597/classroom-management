<script setup lang="ts">
/**
 * AppTabs — แท็บขีดเส้นใต้แบบพรีวิว SyncRoom v2 (เส้นใต้ 3px โค้งมน)
 */
export interface AppTabItem {
  value: string;
  label: string;
  count?: number;
}

withDefaults(
  defineProps<{
    modelValue: string;
    tabs: readonly AppTabItem[];
    groupLabel: string;
    variant?: 'underline' | 'segmented';
  }>(),
  { variant: 'underline' },
);

const emit = defineEmits<{ 'update:modelValue': [value: string] }>();

const onKeydown = (event: KeyboardEvent) => {
  const keys = ['ArrowLeft', 'ArrowRight', 'Home', 'End'];
  if (!keys.includes(event.key)) return;

  const container = event.currentTarget as HTMLElement | null;
  if (!container) return;

  const buttons = Array.from(container.querySelectorAll<HTMLButtonElement>('button[role="tab"]'));
  if (buttons.length === 0) return;

  event.preventDefault();
  const focused = buttons.indexOf(document.activeElement as HTMLButtonElement);
  const current =
    focused >= 0
      ? focused
      : buttons.findIndex((button) => button.getAttribute('aria-selected') === 'true');
  const from = current >= 0 ? current : 0;
  const last = buttons.length - 1;
  let next = from;

  if (event.key === 'Home') next = 0;
  else if (event.key === 'End') next = last;
  else if (event.key === 'ArrowLeft') next = from <= 0 ? last : from - 1;
  else if (event.key === 'ArrowRight') next = from >= last ? 0 : from + 1;

  const target = buttons[next];
  if (!target) return;
  target.focus();
  emit('update:modelValue', target.dataset.value ?? '');
};
</script>

<template>
  <div
    v-if="variant === 'segmented'"
    class="flex w-full items-center gap-1 rounded-control border border-line bg-surface p-1"
  >
    <div
      class="flex w-full items-center gap-1"
      role="tablist"
      :aria-label="groupLabel"
      @keydown="onKeydown"
    >
      <button
        v-for="tab in tabs"
        :key="tab.value"
        type="button"
        role="tab"
        :data-value="tab.value"
        :aria-selected="modelValue === tab.value"
        :tabindex="modelValue === tab.value ? 0 : -1"
        class="flex min-h-11 flex-1 items-center justify-center gap-1.5 rounded-[9px] px-3 py-2 text-sm font-semibold transition-colors"
        :class="
          modelValue === tab.value
            ? 'bg-brand text-white'
            : 'text-ink-2 hover:bg-canvas hover:text-ink-1'
        "
        @click="emit('update:modelValue', tab.value)"
      >
        {{ tab.label }}
        <span
          v-if="tab.count !== undefined"
          class="num rounded-full px-1.5 py-0.5 text-xs font-bold"
          :class="modelValue === tab.value ? 'bg-surface/20 text-white' : 'bg-canvas text-ink-3'"
        >
          {{ tab.count }}
        </span>
      </button>
    </div>
  </div>

  <div
    v-else
    class="sr-tabs border-b border-line"
    role="tablist"
    :aria-label="groupLabel"
    @keydown="onKeydown"
  >
    <button
      v-for="tab in tabs"
      :key="tab.value"
      type="button"
      role="tab"
      :data-value="tab.value"
      :aria-selected="modelValue === tab.value"
      :tabindex="modelValue === tab.value ? 0 : -1"
      class="inline-flex items-center justify-center gap-1.5"
      :class="modelValue === tab.value ? 'active' : ''"
      @click="emit('update:modelValue', tab.value)"
    >
      <span>{{ tab.label }}</span>
      <span
        v-if="tab.count !== undefined"
        class="sr-count !h-5 !min-w-[20px] !text-xs"
      >
        {{ tab.count }}
      </span>
    </button>
  </div>
</template>
