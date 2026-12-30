<script setup lang="ts">
/**
 * 💸 ReceiveMoneyModal — รับเงิน 1 ครั้ง = 1 event (FIN-V2 / Phase 2A–2C)
 *
 * 🎯 หนึ่งครั้งที่กดยืนยัน ⇒ 1 `payment_event` ⇒ REC 1 ใบ (หลายบรรทัด) + DEP ถ้ามีส่วนเกิน
 * 🔒 ใช้ **preview จาก engine ตัวเดียวกับ commit** (P1.5/P2.1) ให้ครูเห็นผลก่อนจ่าย
 * ⚠️ เส้นนี้ไม่เรียก `confirmPayment`/`confirmBatchPayment` (legacy ออกใบเสร็จแยกต่อบิล)
 *
 * 🔴 กฎที่ห้ามพลาด
 *  1. `idempotency_key` สร้าง **ครั้งแรกที่กด** และคงค่าเดิมตอน retry/ล้มเหลว
 *     (สร้างใหม่ = รายการใหม่ ⇒ เงินสองรอบจากเงินก้อนเดียว)
 *  2. preview เป็น snapshot ไม่ใช่สัญญา: ส่ง `expected_outstanding` ให้ backend ตรวจใต้ล็อก
 *     ถ้ามีคนรับเงินระหว่างทาง ⇒ 409 ⇒ โหลดใหม่ + คงเงินสดที่พิมพ์ไว้ + ให้ตรวจอีกครั้ง
 *  3. ถ้ายังไม่ได้พิมพ์เงินเอง การเปิด/ปิดเครดิตหรือเปลี่ยนบิลจะอัปเดตยอดแนะนำทันที
 *     ถ้าพิมพ์แล้วให้คงเงินจริงที่กรอกไว้ และมีปุ่ม "ยอดพอดี" กลับไปใช้ยอดแนะนำ
 *  4. เครดิตล้วน (`amount_received = 0`, `receipt_no = null`) ซ่อนช่องเลือกกระเป๋าและไม่มีปุ่มดาวน์โหลด REC
 *  5. หน้าตรวจยอด (step='review') สรุปผู้จ่าย ยอดเดิม เครดิต เงินเข้า กระเป๋า คงค้าง และเครดิตหลังรับ
 *     กดย้อนกลับไปแก้ต้องเก็บค่าทุกช่องและไฟล์แนบไว้ครบ
 */
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { FinanceService } from '@/services/finance'
import { apiStatus } from '@/services/api'
import type {
  Account,
  AllocationPreviewResponse,
  BillSelection,
  FinancePerson,
  FinanceSettings,
  IndividualAccountItem,
  PaymentEventCreate,
  PaymentEventResult,
} from '@/types/finance'
import { createLatestGuard } from '@/utils/latest'
import { formatMoney, newIdempotencyKey, roundMoney } from '@/utils/money'
import { downloadBlob } from '@/utils/download'
import {
  uploadFinanceFilesWithProgress,
  type AttachmentUploadProgress,
} from '@/utils/financeAttachmentUpload'
import { useDialog } from '@/composables/useDialog'

import AppSheet from '@/components/ui/AppSheet.vue'
import AppButton from '@/components/ui/AppButton.vue'
import AppChip from '@/components/ui/AppChip.vue'
import FormSuccess from '@/components/ui/FormSuccess.vue'
import MoneyInput from '@/components/finance/MoneyInput.vue'
import BillAllocationTable from '@/components/finance/BillAllocationTable.vue'
import FinanceFileUploader from '@/components/finance/FinanceFileUploader.vue'
import ReceiveReviewPanel from '@/components/finance/ReceiveReviewPanel.vue'

const props = withDefaults(
  defineProps<{
    open: boolean
    studentId: number
    studentName: string
    /** ช่องทางชำระเงิน — P2.4/P2.5 ยังไม่ merge ⇒ ส่ง `null` ตอนนี้ */
    channelId?: number | null
    /** ถ้าเปิดจากบิลใบใดใบหนึ่งโดยตรง ⇒ เข้าโหมด manual และเลือกเฉพาะบิลใบนั้น */
    initialBillId?: number | null
  }>(),
  { channelId: null, initialBillId: null },
)

const emit = defineEmits<{
  close: []
  saved: [result: PaymentEventResult]
}>()

const authStore = useAuthStore()
const dialog = useDialog()

// ⚠️ `currentRoomId` เป็น null ได้ตอน hydrate — ปุ่มเปิด modal อยู่ใต้ layout ที่มีห้องแล้วเสมอ
const roomId = computed(() => Number(authStore.currentRoomId ?? 0))

const WARNING_TEXT: Record<string, string> = {
  EXCESS_TO_CREDIT: 'ส่วนเกินจะถูกเก็บเป็นเครดิต',
  PARTIAL_PAYMENT: 'ยังปิดบิลไม่ครบ',
  UNSELECTED_OPEN_BILLS: 'ยังมีบิลเปิดที่ไม่ได้เลือก',
  CREDIT_REMAINS: 'ยังเหลือเครดิต',
  CREDIT_UNUSED_BECAUSE_CASH_COVERED: 'เงินสดพอปิดบิลแล้ว — เครดิตยังอยู่ครบ',
}

const toSatang = (n: number): number => Math.round((Number.isFinite(n) ? n : 0) * 100)
const fromSatang = (s: number): number => s / 100

// ───────────────────────────────────────────────────── state
const account = ref<IndividualAccountItem | null>(null)
const accounts = ref<Account[]>([])
const people = ref<FinancePerson[]>([])
const settings = ref<FinanceSettings | null>(null)

const step = ref<'form' | 'review'>('form')
const amount = ref<number | null>(null)
const hasUserEditedAmount = ref(false)
let isSyncingAmount = false

const useCredit = ref(false)
const excessToCredit = ref(true)
const giveChange = ref(false)
const billSelection = ref<BillSelection>('auto')
const selectedBillIds = ref<number[]>([])
const walletAccountId = ref<number | null>(null)
const receiverPersonId = ref<number | null>(null)
const receiverName = ref('')
const payerName = ref('')
const note = ref('')
/** 📎 หลักฐานการรับเงิน (รูป/PDF) — อัปโหลดหลัง event ถูกสร้าง */
const evidenceFiles = ref<File[]>([])
const pendingRetryFiles = ref<File[]>([])
const isRetryingAttachments = ref(false)
const uploadProgress = ref<AttachmentUploadProgress | null>(null)

const preview = ref<AllocationPreviewResponse | null>(null)
const previewError = ref('')
const isLoadingInit = ref(false)
const isPreviewing = ref(false)
const isSubmitting = ref(false)
const submittedResult = ref<PaymentEventResult | null>(null)
const initError = ref('')

/**
 * 🔑 คีย์กันรับซ้ำ — สร้างเมื่อกดยืนยันครั้งแรกเท่านั้น (ไม่ใช่ตอนเปิดแผ่น:
 * ผู้ใช้อาจเปิดค้างแล้วเปลี่ยนยอด) และรีเซ็ตเฉพาะสำเร็จ/ปิดแผ่น
 */
const attemptKey = ref<string | null>(null)

let previewTimer: ReturnType<typeof setTimeout> | null = null
const initGuard = createLatestGuard()
const previewGuard = createLatestGuard()

// ───────────────────────────────────────────────────── computed
const receivePeople = computed(() =>
  people.value.filter((p) => p.is_active && p.roles.includes('receive')),
)

const creditBalance = computed(() => Number(account.value?.credit_balance ?? 0))
const openBills = computed(() => account.value?.open_bills ?? [])

const selectedOutstandingStang = computed(() => {
  if (billSelection.value === 'manual') {
    const wanted = new Set(selectedBillIds.value)
    return openBills.value
      .filter((b) => wanted.has(b.student_payment_id))
      .reduce((sum, b) => sum + toSatang(Number(b.outstanding)), 0)
  }
  return openBills.value.reduce((sum, b) => sum + toSatang(Number(b.outstanding)), 0)
})

const selectedOutstanding = computed(() => fromSatang(selectedOutstandingStang.value))

const suggestedCreditUsedStang = computed(() => {
  if (!useCredit.value) return 0
  return Math.min(toSatang(creditBalance.value), selectedOutstandingStang.value)
})

const suggestedCashStang = computed(() =>
  Math.max(0, selectedOutstandingStang.value - suggestedCreditUsedStang.value),
)

const suggestedCash = computed(() => fromSatang(suggestedCashStang.value))

/** เงินที่นักเรียนยื่นให้ (สตางค์) */
const tenderedCashStang = computed(() => toSatang(amount.value ?? 0))

/** เงินทอนคืนผู้จ่ายเมื่อเปิดโหมด "ทอนเงินคืน" และเงินที่ยื่นให้มากกว่ายอดที่ต้องเก็บสุทธิ */
const changeAmountStang = computed(() => {
  if (!giveChange.value || selectedOutstandingStang.value <= 0) return 0
  return Math.max(0, tenderedCashStang.value - suggestedCashStang.value)
})

const changeAmount = computed(() => fromSatang(changeAmountStang.value))

/** เงินสดสุทธิที่นำเข้ากระเป๋าจริง (หักเงินทอนออกแล้ว) */
const netCashReceivedStang = computed(() =>
  Math.max(0, tenderedCashStang.value - changeAmountStang.value),
)

const netCashReceived = computed(() => fromSatang(netCashReceivedStang.value))

/** เครดิตล้วน (เงินสดรับ = 0 และใช้เครดิตได้) ⇒ ซ่อนช่องเลือกกระเป๋า */
const isCreditOnly = computed(
  () =>
    netCashReceivedStang.value === 0 &&
    useCredit.value &&
    toSatang(creditBalance.value) > 0,
)

const requireReceiver = computed(() => settings.value?.require_receiver ?? false)
const hasWallet = computed(() => walletAccountId.value !== null)
const selectedWalletName = computed(
  () => accounts.value.find((a) => a.id === walletAccountId.value)?.account_name ?? null,
)

/** เงื่อนไขพอสำหรับเรียก preview — เงินสด > 0 หรือเครดิต > 0 (และ manual ต้องเลือกบิลเมื่อไม่เติมเครดิตล้วน) */
const canPreview = computed(() => {
  const cash = amount.value ?? 0
  if (!(cash > 0 || (useCredit.value && creditBalance.value > 0))) return false
  if (
    billSelection.value === 'manual' &&
    selectedBillIds.value.length === 0 &&
    !(cash > 0 && excessToCredit.value)
  ) {
    return false
  }
  return true
})

const canProceedToReview = computed(
  () =>
    !isSubmitting.value &&
    !!preview.value &&
    !previewError.value &&
    (isCreditOnly.value || hasWallet.value) &&
    !(requireReceiver.value && receiverPersonId.value === null),
)

const submitDisabled = computed(() => !canProceedToReview.value)

const warningTexts = computed(() =>
  (preview.value?.warnings ?? []).map((code) => WARNING_TEXT[code] ?? code),
)

const successHint = computed(() => {
  const result = submittedResult.value
  if (!result) return ''
  if (!result.receipt_no && Number(result.credit_used) > 0) {
    return 'ใช้เครดิตปิดบิล — ไม่มีเงินสด จึงไม่มีใบเสร็จใหม่'
  }
  const parts: string[] = []
  if (result.receipt_no) parts.push(`เลขที่ ${result.receipt_no}`)
  if (result.deposit_no) parts.push(`ใบรับเงินล่วงหน้า ${result.deposit_no}`)
  return parts.join(' · ')
})

const sheetTitle = computed(() => {
  if (submittedResult.value) return 'ผลการรับเงิน'
  if (step.value === 'review') return `ตรวจยอดก่อนบันทึก — ${props.studentName}`
  return `รับเงิน — ${props.studentName}`
})

const errorMessage = (error: unknown): string =>
  error instanceof Error && error.message ? error.message : 'เกิดข้อผิดพลาดจาก API'

/** ข้อความจาก backend code → ภาษาที่ผู้ใช้ต้องตัดสินใจได้ */
const friendlyPreviewError = (error: unknown): string => {
  const msg = errorMessage(error)
  if (msg.includes('EXCESS_NOT_ALLOWED')) {
    return 'ยอดรับเกินยอดที่ใช้ปิดบิล — เปิด "เก็บส่วนเกินเป็นเครดิต" หรือลดยอด'
  }
  if (msg.includes('INVALID_AMOUNT')) return 'ยอดเงินไม่ถูกต้อง'
  return msg
}

const syncAmountToSuggested = () => {
  isSyncingAmount = true
  try {
    amount.value = suggestedCashStang.value > 0 ? suggestedCash.value : null
  } finally {
    isSyncingAmount = false
  }
}

const onAmountChange = (val: number | null) => {
  if (!isSyncingAmount) {
    hasUserEditedAmount.value = true
  }
  amount.value = val
}

const applyExactSuggested = () => {
  hasUserEditedAmount.value = false
  syncAmountToSuggested()
}

// ───────────────────────────────────────────────────── init
const resetForm = () => {
  step.value = 'form'
  isSyncingAmount = true
  amount.value = null
  isSyncingAmount = false
  hasUserEditedAmount.value = false
  useCredit.value = false
  excessToCredit.value = true
  giveChange.value = false
  billSelection.value = 'auto'
  selectedBillIds.value = []
  note.value = ''
  evidenceFiles.value = []
  pendingRetryFiles.value = []
  uploadProgress.value = null
  preview.value = null
  previewError.value = ''
  initError.value = ''
  submittedResult.value = null
  attemptKey.value = null
}

const initialize = async () => {
  const token = initGuard.begin()
  resetForm()
  isLoadingInit.value = true

  try {
    const [detail, accountList, personList, financeSettings] = await Promise.all([
      FinanceService.getIndividualAccount(roomId.value, props.studentId),
      FinanceService.getAccounts(roomId.value),
      FinanceService.getPeople(roomId.value, { active: true }),
      FinanceService.getFinanceSettings(roomId.value),
    ])
    if (!initGuard.isCurrent(token)) return

    account.value = detail
    accounts.value = accountList
    people.value = personList
    settings.value = financeSettings

    payerName.value = props.studentName
    walletAccountId.value =
      financeSettings.default_wallet_account_id ?? accountList[0]?.id ?? null

    const receivers = personList.filter(
      (p) => p.is_active && p.roles.includes('receive'),
    )
    const defaultReceiver =
      financeSettings.default_receiver_person_id !== null
        ? receivers.find((p) => p.person_id === financeSettings.default_receiver_person_id)
        : undefined
    const receiver = defaultReceiver ?? receivers[0]
    receiverPersonId.value = receiver?.person_id ?? null
    receiverName.value = receiver?.display_name ?? ''

    // 🎯 เปิดจากบิลใบใดใบหนึ่ง ⇒ เข้าโหมด manual และเลือกเฉพาะบิลใบนั้น
    if (
      props.initialBillId !== null &&
      detail.open_bills.some((b) => b.student_payment_id === props.initialBillId)
    ) {
      billSelection.value = 'manual'
      selectedBillIds.value = [props.initialBillId]
    }

    useCredit.value = Number(detail.credit_balance) > 0
    syncAmountToSuggested()
  } catch (error) {
    if (!initGuard.isCurrent(token)) return
    const status = apiStatus(error)
    if (status === 404) {
      await dialog.alert('ไม่พบนักเรียน', 'นักเรียนอาจถูกลบหรือไม่ได้อยู่ในห้องนี้', 'error')
      emit('close')
      return
    }
    initError.value =
      status === 403 ? 'ไม่มีสิทธิ์รับเงิน' : errorMessage(error)
  } finally {
    if (initGuard.isCurrent(token)) isLoadingInit.value = false
  }

  if (initGuard.isCurrent(token)) schedulePreview()
}

/** โหลดเฉพาะบิล/เครดิตใหม่หลัง 409 — ไม่รื้อค่าที่ผู้ใช้พิมพ์ */
const refreshAccount = async () => {
  try {
    account.value = await FinanceService.getIndividualAccount(roomId.value, props.studentId)
  } catch {
    // ปล่อยข้อมูลเดิมไว้ — preview รอบถัดไปจะแจ้ง error เองถ้ายังปิดบิลไม่ได้
  }
}

// ───────────────────────────────────────────────────── preview
const buildPreviewPayload = () => ({
  student_id: props.studentId,
  amount_received: roundMoney(netCashReceived.value).toFixed(2),
  use_credit: useCredit.value,
  excess_action:
    !giveChange.value && excessToCredit.value ? ('credit' as const) : ('none' as const),
  bill_selection: billSelection.value,
  bill_ids: billSelection.value === 'manual' ? [...selectedBillIds.value] : [],
  channel_id: props.channelId ?? null,
})

const runPreview = async () => {
  if (isLoadingInit.value || !canPreview.value) return
  const token = previewGuard.begin()
  isPreviewing.value = true
  previewError.value = ''

  try {
    const res = await FinanceService.previewPaymentEvent(roomId.value, buildPreviewPayload())
    if (!previewGuard.isCurrent(token)) return
    preview.value = res
  } catch (error) {
    if (!previewGuard.isCurrent(token)) return
    preview.value = null
    const status = apiStatus(error)
    if (status === 409) {
      await dialog.alert(
        'ข้อมูลบิลเปลี่ยน',
        'บิลถูกปิดหรือมียอดเปลี่ยน — กำลังโหลดข้อมูลใหม่',
        'warning',
      )
      if (!previewGuard.isCurrent(token)) return
      await refreshAccount()
      if (previewGuard.isCurrent(token)) void runPreview()
      return
    }
    if (status === 404) {
      await dialog.alert('ไม่พบนักเรียน', 'นักเรียนอาจถูกลบหรือไม่ได้อยู่ในห้องนี้', 'error')
      emit('close')
      return
    }
    previewError.value = friendlyPreviewError(error)
  } finally {
    if (previewGuard.isCurrent(token)) isPreviewing.value = false
  }
}

const schedulePreview = () => {
  if (previewTimer) clearTimeout(previewTimer)
  preview.value = null
  previewError.value = ''
  if (isLoadingInit.value || !canPreview.value) return
  previewTimer = setTimeout(() => void runPreview(), 350)
}

// ถ้าผู้ใช้ยังไม่ได้พิมพ์จำนวนเงินเอง ⇒ ปรับยอดแนะนำทันทีเมื่อเปลี่ยนตัวเลือกเครดิตหรือบิล
watch(
  [useCredit, billSelection, selectedBillIds],
  () => {
    if (isLoadingInit.value) return
    if (!hasUserEditedAmount.value) {
      syncAmountToSuggested()
    }
  },
  { deep: true },
)

watch(excessToCredit, (val) => {
  if (val && giveChange.value) giveChange.value = false
})

watch(giveChange, (val) => {
  if (val && excessToCredit.value) excessToCredit.value = false
})

watch(
  [amount, useCredit, excessToCredit, giveChange, billSelection, selectedBillIds],
  schedulePreview,
  { deep: true },
)

// ผู้รับเงินจากรายการ person — ชื่อล็อกตาม person; เลือก "ไม่ระบุ" แล้วพิมพ์เองได้
watch(receiverPersonId, (id) => {
  if (id === null) return
  const person = receivePeople.value.find((p) => p.person_id === id)
  if (person) receiverName.value = person.display_name
})

// ───────────────────────────────────────────────────── review / submit
const openReview = () => {
  if (!canProceedToReview.value) return
  step.value = 'review'
}

const backToForm = () => {
  if (isSubmitting.value) return
  step.value = 'form'
}

const submit = async () => {
  if (submitDisabled.value || isSubmitting.value) return
  const key = (attemptKey.value ??= newIdempotencyKey())
  isSubmitting.value = true

  try {
    const payload: PaymentEventCreate = {
      ...buildPreviewPayload(),
      idempotency_key: key,
      wallet_account_id: isCreditOnly.value ? null : walletAccountId.value,
      payer_name: payerName.value.trim() || null,
      payer_person_id: null,
      receiver_person_id: receiverPersonId.value,
      receiver_name: receiverName.value.trim() || null,
      note: note.value.trim() || null,
      event_at: null,
      expected_outstanding: selectedOutstanding.value.toFixed(2),
    }
    const result = await FinanceService.createPaymentEvent(roomId.value, payload)

    // 📎 อัปหลักฐานหลัง event ถูกสร้างสำเร็จ — ห้าม throw เข้า catch หลัก
    //    (เงินถูกบันทึกแล้ว → หากบางไฟล์ล้ม แสดงปุ่มลองแนบเฉพาะไฟล์ที่ค้างบนหน้าสำเร็จ)
    pendingRetryFiles.value = []
    if (evidenceFiles.value.length) {
      const uploadRes = await uploadFinanceFilesWithProgress({
        roomId: roomId.value,
        ownerType: 'payment_event',
        ownerId: result.event_id,
        files: evidenceFiles.value,
        kind: 'payment_proof',
        onProgress: (p) => {
          uploadProgress.value = p
        },
      })
      uploadProgress.value = null
      if (uploadRes.failed.length) {
        pendingRetryFiles.value = uploadRes.failed.map((f) => f.file)
      }
    }

    submittedResult.value = result
    attemptKey.value = null
    emit('saved', result)
  } catch (error) {
    const status = apiStatus(error)
    if (status === 409) {
      await dialog.alert(
        'ข้อมูลบิลเปลี่ยน',
        'บิลถูกปิดหรือมียอดเปลี่ยน — กำลังโหลดข้อมูลใหม่ กรุณาตรวจยอดก่อนยืนยันอีกครั้ง',
        'warning',
      )
      // คงเงินที่ผู้ใช้พิมพ์ไว้ + กลับไปหน้าฟอร์มเพื่อดูยอดล่าสุดและคำนวณใหม่
      step.value = 'form'
      await refreshAccount()
      schedulePreview()
      return
    }
    if (status === 403) {
      await dialog.alert('ไม่มีสิทธิ์รับเงิน', 'บัญชีนี้ไม่มีสิทธิ์ MANAGE_FINANCE', 'error')
      return
    }
    if (status === 404) {
      await dialog.alert('ไม่พบนักเรียน', 'นักเรียนอาจถูกลบหรือไม่ได้อยู่ในห้องนี้', 'error')
      emit('close')
      return
    }
    const msg = errorMessage(error)
    await dialog.alert(
      'บันทึกไม่สำเร็จ',
      msg.includes('BILL_NOT_OPEN')
        ? 'บิลถูกปิดหรือมียอดเปลี่ยน — กำลังโหลดข้อมูลใหม่'
        : msg,
      'error',
    )
  } finally {
    isSubmitting.value = false
  }
}

// ───────────────────────────────────────────────────── retry attachments / close / download
const retryPendingAttachments = async () => {
  const result = submittedResult.value
  if (!result || !pendingRetryFiles.value.length || isRetryingAttachments.value) return
  isRetryingAttachments.value = true
  try {
    const uploadRes = await uploadFinanceFilesWithProgress({
      roomId: roomId.value,
      ownerType: 'payment_event',
      ownerId: result.event_id,
      files: pendingRetryFiles.value,
      kind: 'payment_proof',
      onProgress: (p) => {
        uploadProgress.value = p
      },
    })
    pendingRetryFiles.value = uploadRes.failed.map((f) => f.file)
    if (!pendingRetryFiles.value.length) {
      dialog.notify('แนบไฟล์หลักฐานครบแล้ว')
    }
  } finally {
    isRetryingAttachments.value = false
    uploadProgress.value = null
  }
}

const closeSheet = () => {
  // 🧹 ทิ้งความพยายามที่ยังไม่สำเร็จ: เปิดใหม่ต้องเป็น "การกดครั้งใหม่"
  attemptKey.value = null
  pendingRetryFiles.value = []
  emit('close')
}

const downloadDoc = async (receiptNo: string) => {
  try {
    const blob = await FinanceService.downloadReceiptPdf(roomId.value, receiptNo)
    downloadBlob(blob, `${receiptNo}.pdf`)
  } catch (error) {
    await dialog.alert('ดาวน์โหลดไม่สำเร็จ', errorMessage(error), 'error')
  }
}

// ─────── เปิดแผ่น (หรือเปลี่ยนนักเรียน/บิลตั้งต้น) ⇒ รีเซ็ตแล้วโหลดใหม่; ปิดแผ่น ⇒ ทิ้งคีย์
watch(
  () => [props.open, props.studentId, props.initialBillId] as const,
  ([open]) => {
    if (!open) {
      attemptKey.value = null
      return
    }
    void initialize()
  },
  { immediate: true },
)

onBeforeUnmount(() => {
  if (previewTimer) clearTimeout(previewTimer)
})
</script>

<template>
  <AppSheet
    :open="open"
    label="รับเงิน"
    :title="sheetTitle"
    :description="
      submittedResult
        ? undefined
        : step === 'review'
          ? 'ตรวจสอบยอดเงินเข้ากระเป๋า เครดิต และยอดคงค้างก่อนบันทึกจริง'
          : 'หนึ่งครั้งที่ยืนยัน = 1 รายการรับเงิน + ใบเสร็จ 1 ใบ'
    "
    size="form"
    :dismissible="!isSubmitting"
    @close="isSubmitting ? undefined : closeSheet()"
  >
    <!-- ═══════════════════════ ผลสำเร็จ ═══════════════════════ -->
    <FormSuccess
      v-if="submittedResult"
      title="บันทึกรับเงินแล้ว"
      :hint="successHint"
    >
      <AppButton
        v-if="submittedResult.receipt_no"
        variant="primary"
        @click="downloadDoc(submittedResult.receipt_no)"
      >
        <i class="bi bi-download" aria-hidden="true"></i>
        ดาวน์โหลดใบเสร็จ
      </AppButton>
      <AppButton
        v-if="submittedResult.deposit_no"
        variant="secondary"
        @click="downloadDoc(submittedResult.deposit_no)"
      >
        <i class="bi bi-download" aria-hidden="true"></i>
        ดาวน์โหลด DEP
      </AppButton>
      <AppButton variant="secondary" @click="closeSheet">เสร็จสิ้น</AppButton>

      <div
        v-if="pendingRetryFiles.length"
        class="mt-4 w-full rounded-control border border-warn-200 bg-warn-50 p-3 text-left text-sm text-warn-700"
        data-testid="receive-retry-attachments"
      >
        <p class="font-bold">
          บันทึกการรับเงินสำเร็จแล้ว แต่แนบไม่สำเร็จ {{ pendingRetryFiles.length }} ไฟล์
        </p>
        <p class="mt-1 text-xs text-ink-2">
          ลองแนบเฉพาะไฟล์ที่ค้างเข้ากับรายการนี้ได้ทันทีโดยไม่บันทึกเงินซ้ำ:
          {{ pendingRetryFiles.map((f) => f.name).join(', ') }}
        </p>
        <AppButton
          class="mt-2"
          variant="secondary"
          :loading="isRetryingAttachments"
          @click="retryPendingAttachments"
        >
          <i class="bi bi-arrow-clockwise" aria-hidden="true"></i>
          ลองแนบ {{ pendingRetryFiles.length }} ไฟล์ใหม่
        </AppButton>
      </div>

      <dl class="mt-4 grid w-full grid-cols-1 gap-1 text-left text-sm sm:grid-cols-3">
        <div>
          <dt class="text-caption text-ink-3">ปิดบิล</dt>
          <dd class="num font-bold text-ink-1">
            {{ formatMoney(Number(submittedResult.total_applied)) }}
          </dd>
        </div>
        <div>
          <dt class="text-caption text-ink-3">ใช้เครดิต</dt>
          <dd class="num font-bold text-ink-1">
            {{ formatMoney(Number(submittedResult.credit_used)) }}
          </dd>
        </div>
        <div>
          <dt class="text-caption text-ink-3">เก็บเป็นเครดิต</dt>
          <dd class="num font-bold text-ink-1">
            {{ formatMoney(Number(submittedResult.credit_added)) }}
          </dd>
        </div>
      </dl>
    </FormSuccess>

    <!-- ═══════════════════════ หน้าตรวจยอด (Step 2) ═══════════════════════ -->
    <ReceiveReviewPanel
      v-else-if="step === 'review' && preview"
      :payer-name="payerName || studentName"
      :receiver-name="receiverName || '—'"
      :wallet-name="isCreditOnly ? null : selectedWalletName"
      :outstanding-before="selectedOutstanding"
      :credit-before="creditBalance"
      :amount-received="roundMoney(netCashReceived)"
      :amount-tendered="roundMoney(amount ?? 0)"
      :change-amount="changeAmount"
      :preview="preview"
      :note="note.trim() || undefined"
      :evidence-count="evidenceFiles.length"
    />

    <!-- ═══════════════════════ ฟอร์ม (Step 1) ═══════════════════════ -->
    <div v-else class="space-y-4">
      <div v-if="isLoadingInit" class="space-y-2">
        <div class="h-24 animate-pulse rounded-control bg-canvas"></div>
        <div class="h-10 animate-pulse rounded-control bg-canvas"></div>
      </div>

      <p
        v-else-if="initError"
        class="rounded-control border border-danger-200 bg-danger-50 px-3 py-2 text-sm text-danger-700"
      >
        {{ initError }}
      </p>

      <template v-else>
        <!-- แถบสรุปยอดตั้งต้น (ค้าง / เครดิต / แนะนำจ่ายวันนี้) -->
        <div class="flex flex-wrap items-center justify-between gap-2 rounded-control border border-line bg-canvas px-3 py-2.5 text-sm">
          <div class="flex flex-wrap items-center gap-x-4 gap-y-1">
            <span class="text-ink-3">
              ค้าง <strong class="num text-ink-1">{{ formatMoney(selectedOutstanding) }}</strong>
            </span>
            <span v-if="creditBalance > 0" class="text-ink-3">
              เครดิต <strong class="num text-ok-600">{{ formatMoney(creditBalance) }}</strong>
            </span>
          </div>
          <button
            type="button"
            class="inline-flex min-h-11 items-center gap-1 rounded-control border border-line bg-surface px-3 py-1.5 text-xs font-medium text-brand-700 hover:bg-brand-50"
            :disabled="isSubmitting"
            @click="applyExactSuggested"
          >
            <i class="bi bi-magic" aria-hidden="true"></i>
            ยอดพอดี (<span class="num">{{ formatMoney(suggestedCash) }}</span>)
          </button>
        </div>

        <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
          <MoneyInput
            :model-value="amount"
            label="เงินสดที่รับจริง"
            :hint="
              creditBalance > 0
                ? `แนะนำรับเพิ่ม ${formatMoney(suggestedCash)}`
                : `ยอดค้าง ${formatMoney(selectedOutstanding)}`
            "
            autofocus
            @update:model-value="onAmountChange"
          />

          <div v-if="!isCreditOnly" class="space-y-2">
            <label class="field-label" for="receive-wallet">กระเป๋าที่รับเงิน</label>
            <select id="receive-wallet" v-model="walletAccountId" class="field">
              <option :value="null" disabled>— เลือกกระเป๋า —</option>
              <option v-for="acc in accounts" :key="acc.id" :value="acc.id">
                {{ acc.account_name }}
              </option>
            </select>
            <p v-if="!hasWallet" class="text-caption text-danger-700">
              ยังไม่มีกระเป๋าเงิน — สร้างกระเป๋าก่อนรับเงิน
            </p>
          </div>

          <div
            v-else
            class="flex items-center rounded-control border border-ok-200 bg-ok-50 px-3 py-2.5 text-xs text-ok-700"
          >
            <span>
              <i class="bi bi-check-circle me-1" aria-hidden="true"></i>
              เครดิตครอบคลุมยอดทั้งหมด — ไม่มีการรับเงินสดเข้ากระเป๋า
            </span>
          </div>
        </div>

        <div class="space-y-1 rounded-control border border-line px-3 py-1.5">
          <label class="flex min-h-11 cursor-pointer items-center gap-2.5 text-sm">
            <input
              v-model="useCredit"
              type="checkbox"
              class="h-5 w-5 shrink-0 accent-brand"
              :disabled="creditBalance <= 0"
            />
            <span>
              ใช้เครดิตคงเหลือปิดบิล
              <span class="num text-ink-3">({{ formatMoney(creditBalance) }})</span>
            </span>
          </label>
          <label class="flex min-h-11 cursor-pointer items-center gap-2.5 text-sm">
            <input v-model="excessToCredit" type="checkbox" class="h-5 w-5 shrink-0 accent-brand" />
            <span>เงินเกิน: เก็บเป็นเครดิตของนักเรียน (ไม่ติ๊ก = ปฏิเสธยอดเกิน)</span>
          </label>
          <label
            v-if="selectedOutstandingStang > 0"
            class="flex min-h-11 cursor-pointer items-center gap-2.5 text-sm"
          >
            <input v-model="giveChange" type="checkbox" class="h-5 w-5 shrink-0 accent-brand" />
            <span>
              เงินเกิน: ทอนเงินคืนผู้จ่าย
              <strong v-if="changeAmount > 0" class="num ms-1 text-brand-700">
                (ทอน {{ formatMoney(changeAmount) }} · เข้ากระเป๋า {{ formatMoney(netCashReceived) }})
              </strong>
            </span>
          </label>
        </div>

        <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
          <div>
            <label class="field-label" for="receive-bill-selection">บิลที่จะปิด</label>
            <select id="receive-bill-selection" v-model="billSelection" class="field">
              <option value="auto">ทุกบิลที่ค้าง (ตามลำดับกำหนดชำระ)</option>
              <option value="manual">เลือกบิลเอง</option>
            </select>
          </div>

          <div>
            <label class="field-label" for="receive-receiver">ผู้รับเงิน</label>
            <select
              id="receive-receiver"
              :value="receiverPersonId ?? ''"
              class="field"
              @change="
                receiverPersonId = ($event.target as HTMLSelectElement).value
                  ? Number(($event.target as HTMLSelectElement).value)
                  : null
              "
            >
              <option value="">— พิมพ์ชื่อเอง —</option>
              <option v-for="p in receivePeople" :key="p.person_id" :value="p.person_id">
                {{ p.display_name }}
              </option>
            </select>
            <input
              v-if="receiverPersonId === null"
              v-model="receiverName"
              class="field mt-2"
              placeholder="ชื่อผู้รับเงิน"
              aria-label="ชื่อผู้รับเงิน"
            />
            <p v-if="requireReceiver && receiverPersonId === null" class="mt-1 text-caption text-danger-700">
              ห้องนี้กำหนดให้ต้องเลือกผู้รับเงินจากทะเบียน
            </p>
          </div>
        </div>

        <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
          <div>
            <label class="field-label" for="receive-payer">ผู้ชำระเงิน</label>
            <input id="receive-payer" v-model="payerName" class="field" />
          </div>
          <div>
            <label class="field-label" for="receive-note">หมายเหตุ</label>
            <input id="receive-note" v-model="note" class="field" placeholder="ไม่บังคับ" />
          </div>
        </div>

        <div>
          <label class="field-label">ไฟล์หลักฐาน / สลิป (ไม่บังคับ)</label>
          <FinanceFileUploader
            v-model:files="evidenceFiles"
            owner-type="payment_event"
            kind="payment_proof"
            :max-count="6"
            :image-size-limit-mb="12"
            :max-per-request="6"
            :disabled="isSubmitting"
          />
        </div>

        <!-- 📋 ผลพรีวิว -->
        <div v-if="previewError">
          <p class="rounded-control border border-danger-200 bg-danger-50 px-3 py-2 text-sm text-danger-700">
            {{ previewError }}
          </p>
        </div>

        <div v-else-if="isPreviewing && !preview" class="text-sm text-ink-3">
          <i class="bi bi-hourglass-split me-1" aria-hidden="true"></i>
          กำลังคำนวณการจัดสรร…
        </div>

        <template v-else-if="preview">
          <BillAllocationTable
            v-model="selectedBillIds"
            :bills="openBills"
            :allocations="preview.allocations"
            :selection="billSelection"
            :disabled="isSubmitting"
            :totals="preview"
          />

          <div v-if="warningTexts.length" class="flex flex-wrap gap-1.5">
            <AppChip v-for="text in warningTexts" :key="text" tone="warn" icon="bi-info-circle">
              {{ text }}
            </AppChip>
          </div>

          <p class="text-caption text-ink-3">
            ยังไม่จัดสรร
            <span class="num">{{ formatMoney(Number(preview.remaining_unapplied)) }}</span>
            · ใช้เครดิต
            <span class="num">{{ formatMoney(Number(preview.credit_used)) }}</span>
          </p>
        </template>
      </template>
    </div>

    <template v-if="!submittedResult" #footer>
      <div v-if="step === 'form'" class="flex gap-2">
        <AppButton variant="secondary" block :disabled="isSubmitting" @click="closeSheet">
          ยกเลิก
        </AppButton>
        <AppButton
          variant="primary"
          block
          :disabled="!canProceedToReview"
          @click="openReview"
        >
          ตรวจยอดก่อนบันทึก
        </AppButton>
      </div>
      <div v-else class="flex gap-2">
        <AppButton variant="secondary" block :disabled="isSubmitting" @click="backToForm">
          กลับไปแก้ไข
        </AppButton>
        <AppButton
          variant="primary"
          block
          :loading="isSubmitting"
          :disabled="submitDisabled"
          @click="submit"
        >
          ยืนยันรับเงิน
        </AppButton>
      </div>
    </template>
  </AppSheet>
</template>
