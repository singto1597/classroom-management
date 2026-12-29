<script setup lang="ts">
defineOptions({ name: 'OnboardingView' });

import { computed, ref, onMounted } from 'vue';
import { onBeforeRouteLeave, RouterLink, useRoute, useRouter } from 'vue-router';
import { useAuthStore } from '@/stores/auth';
import { getMyProfile, updateMyProfile, type UserProfileResponse } from '@/services/auth';
import PageIntro from '@/components/ui/PageIntro.vue';
import SkeletonRows from '@/components/ui/SkeletonRows.vue';
import SrIcon from '@/components/syncroom/SrIcon.vue';
import { useDialog } from '@/composables/useDialog';
import { confirmLeave, useUnsavedGuard } from '@/composables/useFormDraft';

import * as ThaiAddressDB from 'thai-address-database';
import type {
  ThaiAddressModule,
  ThaiAddressRecord,
  ThaiAddressSearchFn,
} from 'thai-address-database';

interface AddressOption {
  subDistrict: string;
  district: string;
  province: string;
  zipcode: string;
}

const router = useRouter();
const route = useRoute();
const authStore = useAuthStore();
const dialog = useDialog();

/**
 * `/account/profile` = **แก้ไข** โปรไฟล์เดิม (มีปุ่มยกเลิก กลับไป `/account`)
 * `/onboarding` = กรอกครั้งแรก ก่อนเข้าห้อง (บันทึกแล้วไป `/lobby`)
 */
const isEditMode = computed(() => route.name === 'account-profile');

const form = ref({
  prefix: '',
  first_name: '',
  last_name: '',
  first_name_en: '',
  last_name_en: '',
  nickname: '',
  nickname_en: '',
  birthday: '',
  phone_number: '',
  line_id: '',
  address_house_no: '',
  address_road: '',
  address_sub_district: '',
  address_district: '',
  address_province: '',
  address_post_code: '',
});

const initialSnapshot = ref('');
const hasSaved = ref(false);
const isSubmitting = ref(false);
const isLoadingPage = ref(true);

const isDirty = () => {
  if (isLoadingPage.value || hasSaved.value) return false;
  return JSON.stringify(form.value) !== initialSnapshot.value;
};

useUnsavedGuard(isDirty);
onBeforeRouteLeave(() => confirmLeave(isDirty));

// ---------- Thai address autocomplete ----------
let searchTimeout: ReturnType<typeof setTimeout> | null = null;
const addressSuggestions = ref<AddressOption[]>([]);
const isAddressDropdownOpen = ref(false);
const activeAddressField = ref<
  'address_sub_district' | 'address_district' | 'address_province' | 'address_post_code' | null
>(null);

const onAddressInput = (
  field: 'address_sub_district' | 'address_district' | 'address_province' | 'address_post_code',
) => {
  activeAddressField.value = field;
  const query = String(form.value[field] ?? '').trim();

  if (!query) {
    addressSuggestions.value = [];
    isAddressDropdownOpen.value = false;
    activeAddressField.value = null;
    if (searchTimeout) {
      clearTimeout(searchTimeout);
      searchTimeout = null;
    }
    return;
  }

  if (searchTimeout) {
    clearTimeout(searchTimeout);
    searchTimeout = null;
  }

  searchTimeout = setTimeout(() => {
    const db: ThaiAddressModule = ThaiAddressDB.default || ThaiAddressDB;
    let searchFn: ThaiAddressSearchFn | null = null;

    if (field === 'address_sub_district') {
      searchFn = db.searchAddressByDistrict;
    } else if (field === 'address_district') {
      searchFn = db.searchAddressByAmphoe;
    } else if (field === 'address_province') {
      searchFn = db.searchAddressByProvince;
    } else if (field === 'address_post_code') {
      searchFn = db.searchAddressByZipcode;
    }

    if (!searchFn || typeof searchFn !== 'function') {
      console.warn(
        '[thai-address-database] Specific search function not found for field:',
        field,
        db,
      );
      return;
    }

    try {
      const results = searchFn(query);
      addressSuggestions.value = (results || [])
        .map((item: ThaiAddressRecord) => ({
          subDistrict: item.district || item.subdistrict || item.tambon || '',
          district: item.amphoe || item.district || '',
          province: item.province || item.changwat || '',
          zipcode: String(item.zipcode || item.postcode || ''),
        }))
        .filter(
          (item: AddressOption) =>
            item.subDistrict || item.district || item.province || item.zipcode,
        );

      isAddressDropdownOpen.value = addressSuggestions.value.length > 0;
    } catch (err) {
      console.error('[thai-address-database] Error executing search:', err);
    } finally {
      searchTimeout = null;
    }
  }, 300);
};

const closeAddressDropdown = () => {
  if (searchTimeout) {
    clearTimeout(searchTimeout);
    searchTimeout = null;
  }
  setTimeout(() => {
    isAddressDropdownOpen.value = false;
    activeAddressField.value = null;
  }, 200);
};

const selectAddress = (option: AddressOption) => {
  if (searchTimeout) {
    clearTimeout(searchTimeout);
    searchTimeout = null;
  }
  form.value.address_sub_district = option.subDistrict;
  form.value.address_district = option.district;
  form.value.address_province = option.province;
  form.value.address_post_code = option.zipcode;
  isAddressDropdownOpen.value = false;
  activeAddressField.value = null;
};

const fillFromProfile = (data: UserProfileResponse) => {
  form.value.prefix = data.prefix ?? '';
  form.value.first_name = data.first_name ?? '';
  form.value.last_name = data.last_name ?? '';
  form.value.first_name_en = data.first_name_en ?? '';
  form.value.last_name_en = data.last_name_en ?? '';
  form.value.nickname = data.nickname ?? '';
  form.value.nickname_en = data.nickname_en ?? '';
  form.value.birthday = data.birthday ?? '';
  form.value.phone_number = data.phone_number ?? '';
  form.value.line_id = data.line_id ?? '';
  form.value.address_house_no = data.address_house_no ?? '';
  form.value.address_road = data.address_road ?? '';
  form.value.address_sub_district = data.address_sub_district ?? '';
  form.value.address_district = data.address_district ?? '';
  form.value.address_province = data.address_province ?? '';
  form.value.address_post_code = data.address_post_code ?? '';
};

const fillFromStore = () => {
  form.value.prefix = authStore.prefix ?? '';
  form.value.first_name = authStore.firstName ?? '';
  form.value.last_name = authStore.lastName ?? '';
  form.value.first_name_en = authStore.firstNameEn ?? '';
  form.value.last_name_en = authStore.lastNameEn ?? '';
  form.value.nickname = authStore.nickname ?? '';
  form.value.nickname_en = authStore.nicknameEn ?? '';
  form.value.phone_number = authStore.phoneNumber ?? '';
};

const loadProfile = async () => {
  try {
    if (!authStore.isAuthenticated) {
      fillFromStore();
      return;
    }

    let isLoaded = false;
    while (!isLoaded) {
      try {
        const data = await getMyProfile();
        fillFromProfile(data);
        isLoaded = true;
        void authStore.fetchProfile();
      } catch (error: unknown) {
        console.error('Failed to load profile:', error);

        const { isConfirmed } = await dialog.confirm(
          'ดึงข้อมูลเดิมไม่สำเร็จ',
          'ระบบดึงโปรไฟล์เดิมของคุณไม่ได้ ฟอร์มด้านล่างจึงยังว่างอยู่ — ถ้ากรอกต่อ ข้อมูลเดิมที่มีในระบบจะถูกแทนที่ด้วยสิ่งที่กรอกใหม่',
          { icon: 'warning', confirmButtonText: 'ลองใหม่', cancelButtonText: 'กรอกเอง' },
        );

        if (!isConfirmed) break;
      }
    }

    if (!isLoaded) fillFromStore();
  } finally {
    initialSnapshot.value = JSON.stringify(form.value);
    isLoadingPage.value = false;
  }
};

onMounted(() => {
  void loadProfile();
});

const submitProfile = async () => {
  const OPTIONAL_FIELDS = new Set(['address_road', 'first_name_en', 'last_name_en', 'nickname_en']);
  const requiredFields = (Object.keys(form.value) as Array<keyof typeof form.value>).filter(
    (field) => !OPTIONAL_FIELDS.has(field as string),
  );

  const isAllFilled = requiredFields.every((field) => {
    const value = form.value[field];
    return value && String(value).trim() !== '';
  });

  if (!isAllFilled) {
    void dialog.alert('ข้อมูลไม่ครบ', 'กรุณากรอกข้อมูลในช่องที่มีเครื่องหมาย * ให้ครบถ้วน', 'warning');
    return;
  }

  isSubmitting.value = true;
  try {
    await updateMyProfile({
      ...form.value,
      first_name: form.value.first_name.trim(),
      last_name: form.value.last_name.trim(),
      first_name_en: form.value.first_name_en.trim(),
      last_name_en: form.value.last_name_en.trim(),
      nickname: form.value.nickname.trim(),
      nickname_en: form.value.nickname_en.trim(),
      phone_number: form.value.phone_number.trim(),
      line_id: form.value.line_id.trim(),
      address_house_no: form.value.address_house_no.trim(),
      address_road: form.value.address_road.trim(),
      address_sub_district: form.value.address_sub_district.trim(),
      address_district: form.value.address_district.trim(),
      address_province: form.value.address_province.trim(),
      address_post_code: form.value.address_post_code.trim(),
    });

    await authStore.fetchProfile();
    hasSaved.value = true;
    await router.push(isEditMode.value ? '/account' : '/lobby');
  } catch (error: unknown) {
    const message = error instanceof Error ? error.message : '';
    void dialog.alert('ข้อผิดพลาด', message || 'ไม่สามารถบันทึกข้อมูลได้', 'error');
  } finally {
    isSubmitting.value = false;
  }
};
</script>

<template>
  <div class="space-y-4">
    <PageIntro
      :title="isEditMode ? 'แก้ไขข้อมูลส่วนตัว' : 'กรอกข้อมูลส่วนตัวครั้งแรก'"
      :description="
        isEditMode
          ? 'ใช้ยืนยันตัวตนในทุกห้องเรียน — การเปลี่ยนชื่อไม่กระทบสิทธิ์หรือบทบาทในห้อง'
          : 'กรอกข้อมูลจำเป็นครั้งเดียวเพื่อใช้ยืนยันตัวตนกับรายชื่อในห้องเรียน บันทึกแล้วจะพาไปเลือกห้องเรียน'
      "
    />

    <SkeletonRows v-if="isLoadingPage" :rows="6" height="h-16" />

    <form v-else class="space-y-4" @submit.prevent="submitProfile">
      <!-- ส่วนที่ 1: ข้อมูลจำเป็น (ชื่อไทย + ชื่อเล่น + วันเกิด) -->
      <section class="sr-card space-y-4">
        <div class="sr-section !mb-0">
          <h2>
            <SrIcon name="me" :size="20" class="text-brand" />
            <span>ข้อมูลส่วนตัว</span>
          </h2>
          <span class="sr-tag brand">จำเป็น</span>
        </div>

        <div class="grid grid-cols-1 gap-3.5 sm:grid-cols-2">
          <div class="sm:col-span-2">
            <label class="field-label" for="prefix">
              คำนำหน้า <span class="text-danger-600">*</span>
            </label>
            <select id="prefix" v-model="form.prefix" required class="field">
              <option value="" disabled>เลือกคำนำหน้า</option>
              <option value="นาย">นาย</option>
              <option value="นางสาว">นางสาว</option>
              <option value="เด็กชาย">เด็กชาย (ด.ช.)</option>
              <option value="เด็กหญิง">เด็กหญิง (ด.ญ.)</option>
            </select>
          </div>

          <div>
            <label class="field-label" for="first_name">
              ชื่อจริง <span class="text-danger-600">*</span>
            </label>
            <input
              id="first_name"
              v-model="form.first_name"
              type="text"
              required
              placeholder="สมชาย"
              class="field"
            />
          </div>
          <div>
            <label class="field-label" for="last_name">
              นามสกุล <span class="text-danger-600">*</span>
            </label>
            <input
              id="last_name"
              v-model="form.last_name"
              type="text"
              required
              placeholder="ใจดี"
              class="field"
            />
          </div>

          <div>
            <label class="field-label" for="nickname">
              ชื่อเล่น <span class="text-danger-600">*</span>
            </label>
            <input
              id="nickname"
              v-model="form.nickname"
              type="text"
              required
              placeholder="เช่น โอม"
              class="field"
            />
          </div>
          <div>
            <label class="field-label" for="birthday">
              วันเกิด <span class="text-danger-600">*</span>
            </label>
            <input id="birthday" v-model="form.birthday" type="date" required class="field" />
          </div>
        </div>

        <!-- ช่องภาษาอังกฤษ (ไม่บังคับ) แยกชัดจากช่องบังคับ -->
        <details class="rounded-control border border-line bg-canvas px-3.5 py-1.5">
          <summary class="flex min-h-11 cursor-pointer items-center text-sm font-bold text-ink-2">
            ชื่อภาษาอังกฤษ (ไม่บังคับ — ข้ามได้)
          </summary>
          <div class="mt-3 grid grid-cols-1 gap-3 sm:grid-cols-2">
            <div>
              <label class="field-label" for="first_name_en">ชื่อจริง (อังกฤษ)</label>
              <input
                id="first_name_en"
                v-model="form.first_name_en"
                type="text"
                placeholder="Somchai"
                class="field"
              />
            </div>
            <div>
              <label class="field-label" for="last_name_en">นามสกุล (อังกฤษ)</label>
              <input
                id="last_name_en"
                v-model="form.last_name_en"
                type="text"
                placeholder="Jaidee"
                class="field"
              />
            </div>
            <div>
              <label class="field-label" for="nickname_en">ชื่อเล่น (อังกฤษ)</label>
              <input
                id="nickname_en"
                v-model="form.nickname_en"
                type="text"
                placeholder="เช่น Om"
                class="field"
              />
            </div>
          </div>
        </details>
      </section>

      <!-- ส่วนที่ 2: ข้อมูลการติดต่อ -->
      <section class="sr-card space-y-4">
        <div class="sr-section !mb-0">
          <h2>
            <SrIcon name="chat" :size="20" class="text-brand" />
            <span>ข้อมูลการติดต่อ</span>
          </h2>
          <span class="sr-tag brand">จำเป็น</span>
        </div>

        <div class="grid grid-cols-1 gap-3.5 sm:grid-cols-2">
          <div>
            <label class="field-label" for="phone_number">
              เบอร์โทรศัพท์ <span class="text-danger-600">*</span>
            </label>
            <input
              id="phone_number"
              v-model="form.phone_number"
              type="tel"
              required
              placeholder="081-234-5678"
              class="field"
            />
          </div>
          <div>
            <label class="field-label" for="line_id">
              Line ID <span class="text-danger-600">*</span>
            </label>
            <input
              id="line_id"
              v-model="form.line_id"
              type="text"
              required
              placeholder="เช่น om_2005"
              class="field"
            />
          </div>
        </div>
      </section>

      <!-- ส่วนที่ 3: ที่อยู่ปัจจุบัน -->
      <section class="sr-card space-y-4">
        <div class="sr-section !mb-0">
          <h2>
            <SrIcon name="school" :size="20" class="text-brand" />
            <span>ที่อยู่ปัจจุบัน</span>
          </h2>
          <span class="sr-tag brand">จำเป็น</span>
        </div>

        <div class="grid grid-cols-1 gap-3.5 sm:grid-cols-2">
          <div>
            <label class="field-label" for="address_house_no">
              บ้านเลขที่/หมู่ <span class="text-danger-600">*</span>
            </label>
            <input
              id="address_house_no"
              v-model="form.address_house_no"
              type="text"
              required
              placeholder="123/45 หมู่ 2"
              class="field"
            />
          </div>
          <div>
            <label class="field-label" for="address_road">
              ถนน/ซอย <span class="font-normal text-ink-3">ไม่บังคับ</span>
            </label>
            <input
              id="address_road"
              v-model="form.address_road"
              type="text"
              placeholder="ซอยสุขุมวิท 50"
              class="field"
            />
          </div>

          <div>
            <label class="field-label" for="address_sub_district">
              ตำบล/แขวง <span class="text-danger-600">*</span>
            </label>
            <div class="relative">
              <input
                id="address_sub_district"
                v-model="form.address_sub_district"
                type="text"
                required
                placeholder="พระโขนง"
                class="field"
                @input="onAddressInput('address_sub_district')"
                @focus="onAddressInput('address_sub_district')"
                @blur="closeAddressDropdown"
              />
              <ul
                v-if="isAddressDropdownOpen && activeAddressField === 'address_sub_district'"
                role="listbox"
                class="sr-card absolute z-30 mt-2 max-h-60 w-full overflow-y-auto overscroll-contain !p-0"
              >
                <li
                  v-for="(option, idx) in addressSuggestions"
                  :key="idx"
                  role="option"
                  class="cursor-pointer border-b border-line px-4 py-3 text-sm transition-colors last:border-b-0 hover:bg-canvas"
                  @mousedown.prevent="selectAddress(option)"
                >
                  <span class="font-bold text-ink-1">{{ option.subDistrict }} ต.</span>
                  <span class="text-ink-3">
                    อ. {{ option.district }} จ. {{ option.province }} {{ option.zipcode }}</span
                  >
                </li>
              </ul>
            </div>
          </div>

          <div>
            <label class="field-label" for="address_district">
              อำเภอ/เขต <span class="text-danger-600">*</span>
            </label>
            <div class="relative">
              <input
                id="address_district"
                v-model="form.address_district"
                type="text"
                required
                placeholder="คลองเตย"
                class="field"
                @input="onAddressInput('address_district')"
                @focus="onAddressInput('address_district')"
                @blur="closeAddressDropdown"
              />
              <ul
                v-if="isAddressDropdownOpen && activeAddressField === 'address_district'"
                role="listbox"
                class="sr-card absolute z-30 mt-2 max-h-60 w-full overflow-y-auto overscroll-contain !p-0"
              >
                <li
                  v-for="(option, idx) in addressSuggestions"
                  :key="idx"
                  role="option"
                  class="cursor-pointer border-b border-line px-4 py-3 text-sm transition-colors last:border-b-0 hover:bg-canvas"
                  @mousedown.prevent="selectAddress(option)"
                >
                  <span class="font-bold text-ink-1">{{ option.subDistrict }} ต.</span>
                  <span class="text-ink-3">
                    อ. {{ option.district }} จ. {{ option.province }} {{ option.zipcode }}</span
                  >
                </li>
              </ul>
            </div>
          </div>

          <div>
            <label class="field-label" for="address_province">
              จังหวัด <span class="text-danger-600">*</span>
            </label>
            <div class="relative">
              <input
                id="address_province"
                v-model="form.address_province"
                type="text"
                required
                placeholder="กรุงเทพมหานคร"
                class="field"
                @input="onAddressInput('address_province')"
                @focus="onAddressInput('address_province')"
                @blur="closeAddressDropdown"
              />
              <ul
                v-if="isAddressDropdownOpen && activeAddressField === 'address_province'"
                role="listbox"
                class="sr-card absolute z-30 mt-2 max-h-60 w-full overflow-y-auto overscroll-contain !p-0"
              >
                <li
                  v-for="(option, idx) in addressSuggestions"
                  :key="idx"
                  role="option"
                  class="cursor-pointer border-b border-line px-4 py-3 text-sm transition-colors last:border-b-0 hover:bg-canvas"
                  @mousedown.prevent="selectAddress(option)"
                >
                  <span class="font-bold text-ink-1">{{ option.subDistrict }} ต.</span>
                  <span class="text-ink-3">
                    อ. {{ option.district }} จ. {{ option.province }} {{ option.zipcode }}</span
                  >
                </li>
              </ul>
            </div>
          </div>

          <div>
            <label class="field-label" for="address_post_code">
              รหัสไปรษณีย์ <span class="text-danger-600">*</span>
            </label>
            <div class="relative">
              <input
                id="address_post_code"
                v-model="form.address_post_code"
                type="text"
                inputmode="numeric"
                maxlength="5"
                required
                placeholder="10110"
                class="field"
                @input="onAddressInput('address_post_code')"
                @focus="onAddressInput('address_post_code')"
                @blur="closeAddressDropdown"
              />
              <ul
                v-if="isAddressDropdownOpen && activeAddressField === 'address_post_code'"
                role="listbox"
                class="sr-card absolute z-30 mt-2 max-h-60 w-full overflow-y-auto overscroll-contain !p-0"
              >
                <li
                  v-for="(option, idx) in addressSuggestions"
                  :key="idx"
                  role="option"
                  class="cursor-pointer border-b border-line px-4 py-3 text-sm transition-colors last:border-b-0 hover:bg-canvas"
                  @mousedown.prevent="selectAddress(option)"
                >
                  <span class="font-bold text-ink-1">{{ option.subDistrict }} ต.</span>
                  <span class="text-ink-3">
                    อ. {{ option.district }} จ. {{ option.province }} {{ option.zipcode }}</span
                  >
                </li>
              </ul>
            </div>
          </div>
        </div>
      </section>

      <!-- ปุ่มยืนยัน -->
      <div
        class="flex flex-col-reverse gap-2 pt-1 sm:flex-row sm:items-center sm:justify-end"
      >
        <RouterLink
          v-if="isEditMode"
          to="/account"
          class="btn-soft-ui w-full justify-center sm:w-auto"
        >
          ยกเลิก
        </RouterLink>
        <button
          type="submit"
          class="btn-primary w-full sm:w-auto"
          :disabled="isSubmitting"
          :aria-busy="isSubmitting"
        >
          <span
            v-if="isSubmitting"
            class="inline-block h-4 w-4 animate-spin rounded-full border-2 border-white/40 border-t-white"
            aria-hidden="true"
          ></span>
          <span>
            {{
              isSubmitting
                ? 'กำลังบันทึก...'
                : isEditMode
                  ? 'บันทึกและกลับหน้าบัญชี'
                  : 'บันทึกและไปเลือกห้องเรียน'
            }}
          </span>
          <SrIcon v-if="!isSubmitting" name="chev" :size="18" />
        </button>
      </div>
    </form>
  </div>
</template>
