<script setup lang="ts">
defineOptions({ name: 'LandingView' });

/**
 * 🏠 หน้าแรกสาธารณะ (ก่อนเข้าห้อง) — ตรงกับ publicPage('welcome') ใน SyncRoom-Design-v2.html
 */
import { RouterLink } from 'vue-router';
import SrLogo from '@/components/syncroom/SrLogo.vue';
import SrCampusHero from '@/components/syncroom/SrCampusHero.vue';
import SrIcon, { type SrIconName } from '@/components/syncroom/SrIcon.vue';

const highlights: ReadonlyArray<{ icon: SrIconName; title: string; desc: string }> = [
  { icon: 'task', title: 'งานและโน้ตประจำวัน', desc: 'ติดตามกำหนดส่งและสิ่งที่ต้องเตรียมในแต่ละวัน' },
  { icon: 'cal', title: 'ตารางเรียนและข้อยกเว้น', desc: 'ดูคาบเรียนรายวัน ทั้งสัปดาห์ และชุดแต่งกายพิเศษ' },
  { icon: 'wallet', title: 'การเงินห้องเรียนโปร่งใส', desc: 'รับเงิน แนบสลิป ออกใบเสร็จ และตรวจสอบยอดได้ทุกคน' },
  { icon: 'activity', title: 'กิจกรรมและประกาศ', desc: 'สมัครกิจกรรม เช็กชื่อ และรับแจ้งเตือนผ่าน Discord' },
];
</script>

<template>
  <div class="min-h-[100dvh] bg-canvas px-4 py-8 sm:px-6 sm:py-14">
    <div class="sr-read space-y-5">
      <div class="flex items-center justify-between">
        <RouterLink to="/" class="sr-brand !w-auto">
          <SrLogo :size="38" />
        </RouterLink>
        <RouterLink to="/login" class="btn-primary">
          เข้าสู่ระบบ
        </RouterLink>
      </div>

      <SrCampusHero
        date-label="ระบบบริหารจัดการห้องเรียนครบวงจร"
        greeting="ห้องเรียนของเรา"
        uniform-text="ใช้งานได้ทั้งมือถือและคอมพิวเตอร์"
        period-text="เชื่อมข้อมูลเดียวกันทั้งเว็บและ Discord"
      />

      <section class="sr-card space-y-4">
        <h1 class="font-display text-2xl font-bold text-ink-1">
          รวมทุกเรื่องของห้องไว้ในที่เดียว
        </h1>
        <p class="text-[0.98rem] leading-relaxed text-ink-2">
          ดูงานที่ต้องส่ง ตารางเรียน ประกาศ กิจกรรม ทะเบียนสมาชิก และค่าใช้จ่ายของห้องได้ครบในที่เดียว
          ไม่ต้องถามซ้ำในแชทและตรวจสอบย้อนหลังได้ตลอดเวลา
        </p>

        <div class="flex flex-wrap items-center gap-3 pt-1">
          <RouterLink to="/login" class="btn-primary min-h-[46px] px-6 text-base">
            เข้าสู่ระบบเพื่อเริ่มใช้งาน
          </RouterLink>
        </div>
      </section>

      <div class="grid gap-3.5 sm:grid-cols-2">
        <div
          v-for="item in highlights"
          :key="item.title"
          class="sr-card flex items-start gap-3.5 !p-4"
        >
          <span class="sr-badge tint">
            <SrIcon :name="item.icon" :size="21" />
          </span>
          <div class="min-w-0 flex-1">
            <b class="block text-[0.96rem] font-bold text-ink-1">{{ item.title }}</b>
            <small class="mt-0.5 block text-xs leading-relaxed text-ink-3">{{ item.desc }}</small>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
