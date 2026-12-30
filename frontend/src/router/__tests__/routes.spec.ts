import { describe, it, expect } from 'vitest';
import { routes } from '@/router/routes';
import routesSource from '@/router/routes.ts?raw';
import {
  NAV_ITEMS,
  NAV_TABS,
  MORE_NAV_ITEMS,
  MORE_NAV_GROUPS,
  routeTitles,
} from '@/constants/nav';
import { pageTitle, DEFAULT_TITLE, APP_NAME } from '@/router/meta';

/**
 * 🗺️ ล็อกสัญญาของตาราง route
 *
 * เทสต์ชุดนี้แทน "คนที่ต้องไล่เปิดไฟล์ router ทุกครั้งที่เพิ่มหน้า" —
 * ถ้าเพิ่มหน้าใหม่แล้วลืมตั้งชื่อ/ลืม navTab CI จะพังทันที
 * (เดิมความผิดพลาดแบบนี้เงียบสนิท: แท็บเบราว์เซอร์ค้างชื่อหน้าเก่า)
 */

interface FlatRoute {
  name: string | undefined;
  /** path เต็ม เช่น `/students/:id` */
  path: string;
  title: string | undefined;
  navTab: string | undefined;
  requiresAuth: boolean | undefined;
  isCatchAll: boolean;
}

function joinPath(parent: string, child: string): string {
  if (child.startsWith('/')) return child;
  return `${parent.replace(/\/$/, '')}/${child}`;
}

function flatten(records: unknown[], parentPath = ''): FlatRoute[] {
  return records.flatMap((raw) => {
    const record = raw as {
      path: string;
      name?: string;
      meta?: { title?: string; navTab?: string; requiresAuth?: boolean };
      children?: unknown[];
    };
    const fullPath = joinPath(parentPath, record.path);
    const self: FlatRoute = {
      name: record.name,
      path: fullPath,
      title: record.meta?.title,
      navTab: record.meta?.navTab,
      requiresAuth: record.meta?.requiresAuth,
      isCatchAll: fullPath.includes(':pathMatch'),
    };
    return record.children ? [self, ...flatten(record.children, fullPath)] : [self];
  });
}

const flat = flatten(routes);
const namedRoutes = flat.filter((r): r is FlatRoute & { name: string } => Boolean(r.name));

describe('ทุก route ต้องมีชื่อหน้า (meta.title)', () => {
  it('มี route ที่มีชื่ออยู่จริง (กันเทสต์ผ่านเพราะลิสต์ว่าง)', () => {
    expect(namedRoutes.length).toBeGreaterThan(20);
  });

  it.each(namedRoutes.map((r) => [r.name, r.title] as const))(
    'route "%s" มี title',
    (_name, title) => {
      expect(typeof title).toBe('string');
      expect((title ?? '').trim().length).toBeGreaterThan(0);
    },
  );

  it('ชื่อ route ไม่ซ้ำ', () => {
    const names = namedRoutes.map((r) => r.name);
    expect(new Set(names).size).toBe(names.length);
  });
});

describe('catch-all 404', () => {
  it('เป็น route สุดท้ายเสมอ — ถ้าอยู่ก่อนจะกลืนทุกหน้า', () => {
    expect(flat[flat.length - 1]?.isCatchAll).toBe(true);
  });

  it('ชื่อ not-found และไม่บังคับล็อกอิน', () => {
    const catchAll = flat[flat.length - 1];
    expect(catchAll?.name).toBe('not-found');
    expect(catchAll?.requiresAuth).toBe(false);
  });

  it('มี catch-all แค่ตัวเดียว', () => {
    expect(flat.filter((r) => r.isCatchAll)).toHaveLength(1);
  });
});

describe('เมนู (constants/nav.ts) ต้องชี้ path ที่มีจริง', () => {
  const leafPaths = new Set(flat.map((r) => r.path));

  it.each(NAV_ITEMS.map((item) => [item.name, item.path] as const))(
    'เมนู "%s" (%s) มี route รองรับ',
    (_name, path) => {
      expect(leafPaths.has(path)).toBe(true);
    },
  );

  it('แท็บมือถือทุกแท็บมี route จริง (รวม /more ที่ไม่อยู่ใน NAV_ITEMS)', () => {
    for (const tab of NAV_TABS) {
      expect(leafPaths.has(tab.path)).toBe(true);
    }
  });

  it('แท็บอื่นนอกจาก "เพิ่มเติม" ต้องอยู่ในเมนูหลักด้วย', () => {
    const menuPaths = new Set(NAV_ITEMS.map((item) => item.path));
    for (const tab of NAV_TABS.filter((t) => t.path !== '/more')) {
      expect(menuPaths.has(tab.path)).toBe(true);
    }
  });

  it('หน้า "เพิ่มเติม" = เมนูหลักลบแท็บล่าง', () => {
    const tabPaths = new Set(NAV_TABS.map((tab) => tab.path));
    const expected = NAV_ITEMS.filter((item) => !tabPaths.has(item.path));
    expect(MORE_NAV_ITEMS).toEqual(expected);
  });

  it('ทุกเมนูในหน้า "เพิ่มเติม" ถูกจัดกลุ่มครั้งเดียว — ไม่หาย ไม่ซ้ำ', () => {
    const grouped = MORE_NAV_GROUPS.flatMap((group) => group.items.map((item) => item.path));
    expect(new Set(grouped).size).toBe(grouped.length);
    expect([...grouped].sort()).toEqual(MORE_NAV_ITEMS.map((item) => item.path).sort());
  });

  it('ไม่มี path เมนูซ้ำกัน', () => {
    const paths = NAV_ITEMS.map((item) => item.path);
    expect(new Set(paths).size).toBe(paths.length);
  });
});

describe('routeTitles — แหล่งเดียวของชื่อหน้า', () => {
  it('ทุกคีย์ถูกใช้จริง (ไม่มีชื่อค้างหลังลบหน้า)', () => {
    const used = new Set(namedRoutes.map((r) => r.name));
    const unused = Object.keys(routeTitles).filter((key) => !used.has(key));
    expect(unused).toEqual([]);
  });

  it('ทุก route ที่มีชื่อต้องมีคีย์ใน routeTitles', () => {
    const declared = new Set(Object.keys(routeTitles));
    const missing = namedRoutes.filter((r) => !declared.has(r.name)).map((r) => r.name);
    expect(missing).toEqual([]);
  });
});

describe('หน้าแรกสาธารณะ + โครงสร้าง MainLayout', () => {
  it('มี landing ที่ "/" และไม่บังคับล็อกอิน', () => {
    const landing = flat.find((r) => r.name === 'landing');
    expect(landing?.path).toBe('/');
    expect(landing?.requiresAuth).toBe(false);
  });

  it('path ลูกของ MainLayout เป็น absolute — URL เดิมทั้งหมดต้องไม่เปลี่ยน', () => {
    const appParent = routes.find((r) => r.path === '/app');
    expect(appParent).toBeDefined();
    const children = (appParent?.children ?? []) as unknown as Array<{ path: string }>;
    expect(children.length).toBeGreaterThan(20);
    for (const child of children) {
      expect(child.path.startsWith('/')).toBe(true);
    }
  });
});

describe('เปลือก GlobalLayout — หน้า "นอกห้องเรียน"', () => {
  it('lobby / onboarding / account อยู่ใต้เปลือกเดียวกันและใช้ URL เดิม', () => {
    const globalParent = routes.find((r) => r.path === '/start');
    expect(globalParent).toBeDefined();

    const children = (globalParent?.children ?? []) as unknown as Array<{ path: string }>;
    const paths = children.map((child) => child.path);

    for (const expected of ['/lobby', '/onboarding', '/account', '/account/profile']) {
      expect(paths).toContain(expected);
    }

    // path ลูก absolute ⇒ URL ของผู้ใช้ไม่เปลี่ยนจากการย้ายเข้าเปลือก
    for (const child of children) {
      expect(child.path.startsWith('/')).toBe(true);
    }
  });

  it('บัญชีส่วนกลางไม่บังคับให้มีห้อง — อยู่ในกลุ่ม global ของ guard', () => {
    // ตรวจสัญญาแบบเบา ๆ: route มีจริงและไม่ได้อยู่ใต้ MainLayout
    const account = flat.find((r) => r.name === 'account');
    expect(account?.path).toBe('/account');
    expect(account?.title).toBeTruthy();
    const profile = flat.find((r) => r.name === 'account-profile');
    expect(profile?.path).toBe('/account/profile');
    expect(profile?.title).toBeTruthy();
  });
});

describe('navTab ใต้ MainLayout', () => {
  const mainLayoutChildren = flat.filter(
    (r) => r.path.startsWith('/') && !r.path.startsWith('/lobby') && r.name && !r.isCatchAll,
  );
  const appPages = mainLayoutChildren.filter(
    (r) =>
      ![
        'landing',
        'login',
        'google-callback',
        'discord-callback',
        'onboarding',
        'lobby',
        // 👤 บัญชีส่วนกลางอยู่นอก MainLayout (ไม่มีแท็บล่าง)
        'account',
        'account-profile',
      ].includes(r.name ?? ''),
  );

  it('ทุกหน้าในแอปประกาศ navTab', () => {
    const missing = appPages.filter((r) => !r.navTab).map((r) => r.name);
    expect(missing).toEqual([]);
  });

  it('navTab ใช้ค่าในชุดที่กำหนด (SyncRoom v2: home · tasks · schedules · finance · more)', () => {
    const allowed = new Set(['home', 'tasks', 'schedules', 'finance', 'more']);
    for (const route of appPages) {
      expect(allowed.has(route.navTab ?? '')).toBe(true);
    }
  });

  it('แท็บล่างมือถือเรียง หน้าแรก · งาน · ตารางเรียน · การเงิน · เพิ่มเติม และกิจกรรมอยู่แรกในเพิ่มเติม', () => {
    expect(NAV_TABS.map((t) => t.path)).toEqual([
      '/dashboard',
      '/tasks',
      '/schedules',
      '/finance',
      '/more',
    ]);
    expect(MORE_NAV_GROUPS[0]?.items[0]?.path).toBe('/activities');
  });
});

describe('pageTitle', () => {
  it('ต่อท้ายด้วยชื่อแอป', () => {
    expect(pageTitle('นักเรียน')).toBe(`นักเรียน · ${APP_NAME}`);
  });

  it('ไม่มีชื่อหน้า ⇒ ชื่อแอปเต็ม', () => {
    expect(pageTitle(undefined)).toBe(DEFAULT_TITLE);
    expect(pageTitle('   ')).toBe(DEFAULT_TITLE);
  });
});

/**
 * 🔁 [FIN-V2 / P6.5] ทางเข้าใบเสร็จเดิมถูกยกเป็น redirect — ล็อกไว้เพื่อไม่ให้ใคร
 * "คืน" หน้าเก่าหรือลบ redirect ที่ deep link จาก Discord/บุ๊กมาร์กยังต้องใช้
 */
describe('[P6.5] ทางเข้าเอกสาร legacy', () => {
  interface RawChild {
    path: string;
    name?: string;
    redirect?: unknown;
    meta?: { title?: string; navTab?: string };
  }
  const appChildren = ((routes.find((r) => r.path === '/app')?.children ??
    []) as unknown) as RawChild[];
  const childByPath = (path: string): RawChild | undefined =>
    appChildren.find((r) => r.path === path);

  it('/finance/receipts redirect ไปทะเบียนเอกสาร และไม่มีชื่อ route', () => {
    const legacy = childByPath('/finance/receipts');
    expect(legacy).toBeDefined();
    expect(legacy?.redirect).toEqual({ name: 'finance-documents' });
    // ไม่มี `name` โดยเจตนา — ไม่ต้องมี routeTitles/navTab และโค้ดใหม่ห้ามลิงก์มาที่นี่
    expect(legacy?.name).toBeUndefined();
  });

  it('deep link เก่า /finance/receipts/:receiptNo ยังมีชื่อ + navTab การเงิน', () => {
    const detail = childByPath('/finance/receipts/:receiptNo');
    expect(detail?.name).toBe('finance-receipt-detail');
    expect(detail?.meta?.navTab).toBe('finance');
    expect(detail?.meta?.title).toBeTruthy();
  });

  it('/finance/documents/by-no/:docNo ประกาศก่อน /finance/documents/:docType/:docId', () => {
    const byNo = appChildren.findIndex((r) => r.path === '/finance/documents/by-no/:docNo');
    const byId = appChildren.findIndex((r) => r.path === '/finance/documents/:docType/:docId');
    expect(byNo).toBeGreaterThanOrEqual(0);
    expect(byId).toBeGreaterThanOrEqual(0);
    // static-before-dynamic — ไม่งั้น `by-no` ถูกจับเป็นค่า `:docType`
    expect(byNo).toBeLessThan(byId);
    expect(childByPath('/finance/documents/by-no/:docNo')?.name).toBe('finance-document-by-no');
    expect(childByPath('/finance/documents/by-no/:docNo')?.meta?.navTab).toBe('finance');
  });

  it('ไม่มี route ชี้ ReceiptList.vue / ReceiptDetail.vue แล้ว', () => {
    expect(routesSource).not.toContain('ReceiptList.vue');
    expect(routesSource).not.toContain('ReceiptDetail.vue');
  });
});

/**
 * 🔁 [FIN-V2 / merge] "ผู้ค้างชำระ" + "เงินรับล่วงหน้า" ถูกยุบเข้า "บัญชีรายบุคคล" หน้าเดียว
 *
 * ล็อก redirect ไว้เพราะ deep link เดิม (Discord/บุ๊กมาร์ก/การ์ดบน dashboard รุ่นเก่า)
 * ต้องยังใช้งานได้ และต้องเปิดมาที่ **แท็บที่ถูก** ไม่ใช่แค่หน้าแรกของรายการ
 */
describe('[FIN-V2 / merge] ทางเข้าเก่าของงานเงินรายคน', () => {
  interface RawChild {
    path: string;
    name?: string;
    redirect?: unknown;
  }
  const appChildren = ((routes.find((r) => r.path === '/app')?.children ??
    []) as unknown) as RawChild[];
  const childByPath = (path: string): RawChild | undefined =>
    appChildren.find((r) => r.path === path);

  it('/finance/debtors redirect ไปบัญชีรายบุคคล พร้อมแท็บ "ค้างชำระ"', () => {
    const legacy = childByPath('/finance/debtors');
    expect(legacy).toBeDefined();
    expect(legacy?.redirect).toEqual({
      name: 'finance-individual-accounts',
      query: { status: 'outstanding' },
    });
    // ไม่มี `name` โดยเจตนา — ไม่ต้องมี routeTitles/navTab
    expect(legacy?.name).toBeUndefined();
  });

  it('/finance/credits redirect ไปบัญชีรายบุคคล พร้อมแท็บ "มีเครดิต"', () => {
    const legacy = childByPath('/finance/credits');
    expect(legacy).toBeDefined();
    expect(legacy?.redirect).toEqual({
      name: 'finance-individual-accounts',
      query: { status: 'credit' },
    });
    expect(legacy?.name).toBeUndefined();
  });

  it('ไม่มี route ชี้ DebtorList.vue / CreditList.vue แล้ว', () => {
    expect(routesSource).not.toContain('DebtorList.vue');
    expect(routesSource).not.toContain('CreditList.vue');
  });
});
