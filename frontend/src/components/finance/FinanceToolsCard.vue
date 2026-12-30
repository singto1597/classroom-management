<script setup lang="ts">
/**
 * 🧰 FinanceToolsCard — กล่องเครื่องมือการเงิน 3 แท็บ ตรงกับ financeTools() ใน SyncRoom-Design-v2.html
 */
import { computed, ref } from 'vue';
import AppTabs from '@/components/ui/AppTabs.vue';
import SrIcon, { type SrIconName } from '@/components/syncroom/SrIcon.vue';

const props = withDefaults(
  defineProps<{
    canManageFinance: boolean;
    overBudgetCount?: number;
  }>(),
  { overBudgetCount: 0 },
);

const emit = defineEmits<{
  navigate: [];
}>();

interface ToolLink {
  label: string;
  to: string;
  icon: SrIconName;
  badge?: string;
}

const activeTab = ref<'collect' | 'docs' | 'reports'>('collect');

const tabs = [
  { value: 'collect', label: 'เก็บเงิน' },
  { value: 'docs', label: 'เอกสาร' },
  { value: 'reports', label: 'รายงาน' },
] as const;

const currentLinks = computed<readonly ToolLink[]>(() => {
  if (activeTab.value === 'collect') {
    return [
      { label: 'รายการเก็บเงิน', to: '/finance/collections', icon: 'wallet' },
      { label: 'บัญชีรายคน', to: '/finance/individual-accounts', icon: 'people' },
      { label: 'ค่าปรับ', to: '/finance/fines', icon: 'flag' },
      { label: 'เงินรอส่งมอบ', to: '/finance/custody', icon: 'me' },
      { label: 'ประวัติรายการ', to: '/finance/payment-history', icon: 'clock' },
    ];
  }

  if (activeTab.value === 'docs') {
    return [
      { label: 'ทะเบียนเอกสาร', to: '/finance/documents', icon: 'doc' },
      { label: 'ใบสำคัญจ่าย', to: '/finance/expense-vouchers', icon: 'doc' },
      { label: 'ใบรับเงิน', to: '/finance/income-batches', icon: 'doc' },
      { label: 'ใบรับทราบยอดค้าง', to: '/finance/acknowledgements', icon: 'mail' },
    ];
  }

  const reportLinks: ToolLink[] = [
    {
      label: 'งบประมาณ',
      to: '/finance/budgets',
      icon: 'vote',
      badge: props.overBudgetCount > 0 ? `เกิน ${props.overBudgetCount}` : undefined,
    },
    { label: 'อายุหนี้', to: '/finance/aging', icon: 'clock' },
    { label: 'งบการเงิน', to: '/finance/statements', icon: 'list' },
    { label: 'ปิดงบรายเดือน', to: '/finance/monthly-reports', icon: 'cal' },
  ];

  if (props.canManageFinance) {
    reportLinks.push({
      label: 'ตั้งค่าการเงิน',
      to: '/finance/settings',
      icon: 'settings',
    });
  }

  return reportLinks;
});
</script>

<template>
  <section class="sr-card !py-4">
    <AppTabs
      :model-value="activeTab"
      :tabs="tabs"
      group-label="กลุ่มเครื่องมือการเงิน"
      @update:model-value="activeTab = $event as 'collect' | 'docs' | 'reports'"
    />

    <div class="sr-list">
      <RouterLink
        v-for="item in currentLinks"
        :key="item.to"
        :to="item.to"
        class="sr-item !py-3"
        @click="emit('navigate')"
      >
        <SrIcon :name="item.icon" :size="20" class="shrink-0 text-ink-3" />
        <span class="min-w-0 flex-1 truncate text-[0.94rem] font-normal text-ink-1">
          {{ item.label }}
        </span>
        <span v-if="item.badge" class="sr-tag danger shrink-0">
          {{ item.badge }}
        </span>
        <SrIcon name="chev" :size="17" class="shrink-0 text-ink-3" />
      </RouterLink>
    </div>
  </section>
</template>
