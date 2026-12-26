<script setup lang="ts">
/**
 * 🧰 FinanceToolsCard — กลุ่มเครื่องมือการเงิน 3 แท็บ (เก็บเงิน · เอกสาร · รายงาน)
 *
 * ใช้บนหน้า `/finance` แทนรายการลิงก์ยาว ๆ เพื่อให้เข้าถึงงานเฉพาะทางทั้งหมด
 * ได้ใน 1–2 แตะ โดยปุ่ม "ตั้งค่าการเงิน" ตรวจด้วย `canManageFinance` (ไม่ใช่ `isAdmin`)
 * เพื่อให้เหรัญญิกที่ไม่ได้เป็นแอดมินเข้าตั้งค่าได้จริง
 */
import { computed, ref } from 'vue';
import AppTabs from '@/components/ui/AppTabs.vue';

const props = withDefaults(
  defineProps<{
    canManageFinance: boolean;
    overBudgetCount?: number;
  }>(),
  { overBudgetCount: 0 },
);

interface ToolLink {
  label: string;
  to: string;
  icon: string;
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
      { label: 'รายการเก็บเงิน', to: '/finance/collections', icon: 'bi-box-seam' },
      { label: 'บัญชีรายบุคคล', to: '/finance/individual-accounts', icon: 'bi-person-vcard' },
      { label: 'ค่าปรับ', to: '/finance/fines', icon: 'bi-shield-exclamation' },
      { label: 'เงินสดรอส่งมอบ', to: '/finance/custody', icon: 'bi-person-badge' },
      { label: 'ประวัติการรับเงิน', to: '/finance/payment-history', icon: 'bi-clock-history' },
    ];
  }

  if (activeTab.value === 'docs') {
    return [
      { label: 'ทะเบียนเอกสาร', to: '/finance/documents', icon: 'bi-folder2-open' },
      { label: 'ใบสำคัญจ่าย', to: '/finance/expense-vouchers', icon: 'bi-receipt-cutoff' },
      { label: 'ใบรับเงิน', to: '/finance/income-batches', icon: 'bi-file-earmark-plus' },
      { label: 'ใบรับทราบยอดค้าง', to: '/finance/acknowledgements', icon: 'bi-envelope-paper' },
    ];
  }

  const reportLinks: ToolLink[] = [
    {
      label: 'งบประมาณ',
      to: '/finance/budgets',
      icon: 'bi-piggy-bank',
      badge: props.overBudgetCount > 0 ? `เกิน ${props.overBudgetCount}` : undefined,
    },
    { label: 'รายงานอายุหนี้', to: '/finance/aging', icon: 'bi-bar-chart-steps' },
    { label: 'งบการเงิน', to: '/finance/statements', icon: 'bi-clipboard-data' },
    { label: 'ปิดงบรายเดือน', to: '/finance/monthly-reports', icon: 'bi-file-earmark-bar-graph' },
  ];

  if (props.canManageFinance) {
    reportLinks.push({
      label: 'ตั้งค่าการเงิน',
      to: '/finance/settings',
      icon: 'bi-gear',
    });
  }

  return reportLinks;
});
</script>

<template>
  <section class="page-card overflow-hidden">
    <div class="px-4 pt-2 sm:px-5">
      <AppTabs
        :model-value="activeTab"
        :tabs="tabs"
        group-label="กลุ่มเครื่องมือการเงิน"
        @update:model-value="activeTab = $event as 'collect' | 'docs' | 'reports'"
      />
    </div>

    <div class="divide-y divide-line">
      <RouterLink
        v-for="item in currentLinks"
        :key="item.to"
        :to="item.to"
        class="flex min-h-12 items-center gap-3 px-4 py-2.5 transition-colors hover:bg-canvas active:bg-canvas sm:px-5"
      >
        <i :class="['bi', item.icon, 'w-5 shrink-0 text-center text-base text-ink-3']" aria-hidden="true"></i>
        <span class="min-w-0 flex-1 truncate text-sm font-semibold text-ink-1">
          {{ item.label }}
        </span>
        <span
          v-if="item.badge"
          class="chip shrink-0 bg-danger-50 text-danger-700"
        >
          {{ item.badge }}
        </span>
        <i class="bi bi-chevron-right shrink-0 text-xs text-ink-3" aria-hidden="true"></i>
      </RouterLink>
    </div>
  </section>
</template>
