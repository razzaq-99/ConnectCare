// Shared starter code | Reviewer: Iftikhar. Coordinate interface changes before editing.
import {
  teal,
  navy,
  dark,
  slate,
  line,
  white,
  faint,
  grey,
  mint,
  blue,
  purple,
  orange,
  t,
  p,
  r,
  circ,
  g,
  esc,
  repeat,
  ic,
  svg,
  logo,
  orb,
  backdrop,
  router,
  streetMap,
} from './art.mjs';
export const pages = ['AI Assistant', 'My Connection', 'My Profile'];
export const areas = [],
  plans = [],
  slots = [];
let mode = '';
export function hydrate(state) {
  mode = state.mode;
  const d = { ...state.profile },
    app = state.application;
  areas.splice(0, areas.length, ...state.areas);
  plans.splice(0, plans.length, ...state.quotes.map((q) => [q.name, q.speed_mbps, q.monthly_pkr]));
  d.area = areas.findIndex((a) => a[0] === d.area);
  d.plan = state.quotes.findIndex((q) => q.package_id === app?.quote.package_id);
  if (d.plan < 0) d.plan = 0;
  d.greeting = state.greeting;
  d.app = app;
  const times = [...state.slots];
  if (app?.visit) times.unshift(app.visit);
  times.sort((a, b) => a.start.localeCompare(b.start));
  slots.splice(
    0,
    slots.length,
    ...times.map((t) => [t.day, t.date.slice(-2), t.time, t.date, t.slot_id]),
  );
  d.visit = app?.visit ? slots.findIndex((t) => t[4] === app.visit.slot_id) : -1;
  return d;
}
const shortDate = (date) =>
  new Date(date + 'T12:00:00Z').toLocaleDateString('en-GB', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
    timeZone: 'UTC',
  });
export const fmt = (v) => 'PKR ' + v.toLocaleString('en-US');
export const addr = (d) => areas[d.area][0] + ', Lahore';
export const slot = (d) =>
  d.visit < 0 ? 'No visit scheduled' : slots[d.visit][0] + ', ' + shortDate(slots[d.visit][3]);
export const slotTime = (d) => (d.visit < 0 ? 'Select a time' : slots[d.visit][2]);
export const initials = (d) =>
  d.name
    .trim()
    .split(/\s+/)
    .map((s) => s.slice(0, 1))
    .slice(0, 2)
    .join('')
    .toUpperCase();
const cut = (s, n) => (s.length <= n ? s : s.slice(0, n - 1) + '…');
const hit = (name, label, content, attr = '') =>
  `<g class="action" data-act="${name}" role="button" tabindex="0" aria-label="${esc(label)}" ${attr}>${content}</g>`;
const center = (x, y, str, size = 16, col = navy, b = 400, sp = 0) =>
  t(x, y, str, size, col, b, 'middle', sp);
const card = (x, y, w, h, rad = 20, bg = white) =>
  r(x, y + 3, w, h, '#163D50', rad, 'none', 0, 0.032) + r(x, y, w, h, bg, rad, line, 1.2);
const btn = (x, y, w, title, id, solid = false, h = 44) =>
  g(
    x,
    y,
    hit(
      id,
      title,
      r(0, 0, w, h, solid ? 'url(#send)' : white, 12, solid ? 'none' : '#D4E4E6', 1.3) +
        center(w / 2, h / 2 + 5.4, title, 15, solid ? white : teal, 700, -0.25),
    ),
  );
const badge = (x, y, icon, c, bg, s = 42) =>
  r(x, y, s, s, bg, 13) + ic(icon, x + (s - 23) / 2, y + (s - 23) / 2, 23, c, 1.85);
const edit = (x, y, id, label = 'Edit') =>
  hit(
    id,
    label,
    r(x - 6, y - 6, 68, 36, white, 0) +
      ic('edit', x, y + 1, 17, teal) +
      t(x + 23, y + 16, label, 15, teal, 700),
  );
function top(d, page, m) {
  const w = m ? 450 : 1440,
    h = m ? 136 : 86;
  let c = r(0, 0, w, h, white, 0) + p('M0 ' + h + 'H' + w, line);
  const xpos = m ? 20 : 58;
  c += g(xpos, m ? 18 : 24, hit('page0', 'ConnectCare home', logo()), m ? 0.93 : 1);
  const ax = m ? 410 : 1359,
    ay = m ? 36 : 43;
  c += g(
    ax - 64,
    ay,
    hit(
      'notify',
      'Notifications',
      circ(0, 0, 22, white) +
        ic('bell', -12, -12, 24, dark) +
        (d.seen ? '' : circ(8, -8, 4.7, teal, white, 1.8)),
    ),
  );
  c += g(
    ax,
    ay,
    hit(
      'page2',
      'Open profile',
      circ(0, 0, 21.5, '#D8F3EF') + center(0, 5.5, initials(d), 15, '#026F66', 700),
    ),
  );
  const ns = m ? [134, 166, 126] : [163, 187, 146];
  let nx = m ? 12 : 472;
  if (!m) c += r(nx - 5, 15, 506, 56, '#F2F6F8', 18);
  pages.forEach((label, k) => {
    const on = k === page,
      co = on ? teal : slate;
    let z = m
      ? on
        ? r(2, 2, ns[k] - 4, 48, '#E2F7F3', 13)
        : r(2, 2, ns[k] - 4, 48, white, 13)
      : on
        ? r(0, 2, ns[k], 46, '#DFE7EB', 14) + r(0, 0, ns[k], 46, white, 14, '#E0E9ED')
        : r(0, 0, ns[k], 46, '#F2F6F8', 14);
    const mid = ns[k] / 2;
    if (m) z += center(mid, 31, label, 16, co, on ? 700 : 400, -0.4);
    else
      z +=
        ic(['ai', 'wifi', 'user'][k], mid - [60, 73, 53][k], 12, 22, co, k === 0 ? 2.3 : 1.9) +
        center(mid + 14, 28.5, label, 15.5, co, on ? 700 : 400, -0.22);
    c += g(nx, m ? 73 : 20, hit('page' + k, label, z, on ? 'aria-current="page"' : ''));
    nx += ns[k];
  });
  return c;
}
const footer = (w, y) =>
  center(
    w / 2,
    y,
    mode === 'foundry' ? 'ConnectCare Lite  ·  Microsoft Foundry' : 'ConnectCare Lite  ·  Local demo',
    13.5,
    '#6B7C90',
  );
function launcher(d, m) {
  const width = m ? 450 : 1440,
    mid = width / 2;
  const name = cut(d.name.split(' ')[0], m ? 10 : 14);
  const w = m ? 410 : 862,
    x = (width - w) / 2,
    dy = m ? 389 : 398;
  let c = g(mid - (m ? 59 : 70), m ? 167 : 121, orb(), m ? 0.7375 : 0.875, 'class="orb"');
  c += center(
    mid,
    m ? 321 : 316,
    d.greeting + ', ' + name,
    m ? (name.length > 8 ? 29 : 34) : 46,
    navy,
    700,
    m ? -1.3 : -1.85,
  );
  c += center(
    mid,
    m ? 359 : 357,
    'How can I help with your connection today?',
    m ? 17.5 : 21,
    slate,
    400,
    -0.42,
  );
  let box =
    '<g filter="url(#glow)">' +
    r(0, 10, w, 148, 'url(#frame)', 26, 'none', 0, 0.24) +
    '</g>' +
    r(0, 0, w, 148, white, 24, 'url(#frame)', 1.65);
  if (typeof document === 'undefined')
    box += t(
      24,
      43,
      m ? 'Ask about your internet…' : 'Ask about your plan, coverage or installation…',
      m ? 18 : 19,
      '#72869B',
      400,
      'start',
      -0.23,
    );
  const chip =
    ic('pin', 12, 9, 19, teal, 2) +
    t(38, 24, addr({ area: d.lookup ?? d.area }), 14.5, dark, 400) +
    ic('down', 195, 10, 17, slate);
  box += g(21, 90, hit('loc', 'Choose service area', r(0, 0, 223, 37, '#F1F7F8', 11) + chip));
  box += g(
    w - 71,
    84,
    hit('send', 'Send message', r(0, 0, 50, 48, 'url(#send)', 15) + ic('send', 12, 11, 26, white, 1.8)),
  );
  c += g(x, dy, box);
  const actions = [
    ['pin', 'Check coverage', teal, '#DFF6EF', 'coverage'],
    ['stack', 'Compare plans', blue, '#E8F1FF', 'plans'],
    ['calendar', 'Manage visit', purple, '#F0EBFF', 'visit'],
    ['file', 'Documents', orange, '#FFF0E5', 'docs'],
  ];
  actions.forEach(([ico, label, col, bg, id], i) => {
    const cw = m ? 198 : 203.5,
      y = m ? 560 + Math.floor(i / 2) * 121 : 571;
    const action =
      card(0, 0, cw, 108, 17) +
      badge(17, 15, ico, col, bg, 40) +
      t(18, 86, label, 16.5, navy, 700, 'start', -0.43);
    c += g(x + (cw + (m ? 14 : 16)) * (m ? i % 2 : i), y, hit(id, label, action));
  });
  let z = card(0, 0, w, m ? 142 : 106, 18, '#F6FCFA');
  let ok = d.visit >= 0;
  z +=
    r(21, 21, 62, 64, white, 13, '#CFE3DD') +
    r(21.5, 21.5, 61, 22, '#D8F4ED', 9) +
    r(21.5, 34, 61, 9.5, '#D8F4ED', 0) +
    center(
      52,
      38,
      ok ? shortDate(slots[d.visit][3]).split(' ')[1].toUpperCase() : 'VISIT',
      12,
      teal,
      700,
      0.7,
    ) +
    center(52, 74, ok ? slots[d.visit][1] : '–', 27, navy, 700);
  z += t(
    104,
    46,
    ok
      ? 'Installation scheduled'
      : d.stage === 'approved'
        ? 'Choose a visit time'
        : d.stage === 'active'
          ? 'Connection activated'
          : d.app
            ? 'Documents needed'
            : 'Explore fiber plans',
    m ? 17 : 18,
    navy,
    700,
    'start',
    -0.43,
  );
  z += t(
    104,
    73,
    ok
      ? m
        ? slots[d.visit][0] + '  ·  ' + slotTime(d)
        : slot(d) + '   ·   ' + slotTime(d) + '   ·   ' + addr(d)
      : d.stage === 'approved'
        ? 'Your application is approved.'
        : d.stage === 'active'
          ? 'Your pilot service is active.'
          : d.app
            ? 'Check your document list.'
            : 'Compare prices and speeds.',
    m ? 15 : 15.5,
    slate,
    400,
    'start',
    -0.18,
  );
  z += btn(m ? 104 : w - 165, m ? 91 : 31, 140, 'View details', 'page1', false, m ? 37 : 44);
  c += g(x, m ? 810 : 705, z);
  return c;
}
const heading = (m, title, subtitle) =>
  t(m ? 20 : 166, m ? 199 : 162, title, m ? 32 : 36, navy, 700, 'start', -1.25) +
  t(m ? 20 : 166, m ? 234 : 197, subtitle, m ? 16 : 17, slate, 400, 'start', -0.1);
function planCard(d, m) {
  const q = d.app.quote,
    [l, s, pr] = [q.name, q.speed_mbps, q.monthly_pkr];
  const w = m ? 410 : 514;
  let a = r(0, 0, w, 246, 'url(#plan)', 21);
  a +=
    '<defs><clipPath id="pl"><rect width="' +
    w +
    '" height="246" rx="21"/></clipPath></defs><g clip-path="url(#pl)">' +
    repeat(38, (_, k) =>
      p(
        'M174 ' +
          (222 + k * 72) +
          ' C315 ' +
          (186 + k * 94) +
          ' 321 ' +
          (56 - k * 79) +
          ' 563 ' +
          (83 - k * 96),
        '#55DEC4',
        0.92,
        'opacity=".26"',
      ),
    ) +
    '</g>';
  a += ic('wifi', 25, 27, 22, '#A7F5E7', 2.1) + t(57, 44, l, 18, white, 700, 'start', -0.4);
  a +=
    t(25, 121, s, 53, white, 700, 'start', -2.2) +
    t(s >= 100 ? 130 : 98, 120, 'Mbps', 22, '#C7F3EE', 400, 'start', -0.7);
  a += t(27, 158, fmt(pr) + ' / month', 17, white, 400, 'start', -0.36);
  a += g(m ? 201 : 246, m ? 45 : 7, router(), m ? 0.735 : 0.95);
  a += hit(
    'price',
    'View cost breakdown',
    r(23, 184, 181, 40, '#084F52', 11, '#74B6AC', 1) +
      center(113.5, 209, 'Cost breakdown', 15, white, 700),
  );
  return a;
}
function progress(d, m) {
  let yes = d.visit >= 0,
    done = d.stage === 'active',
    verified = !!d.app.approved;
  const w = m ? 410 : 550;
  let a = card(0, 0, w, 394) + t(26, 45, 'Installation progress', 21, navy, 700, 'start', -0.64);
  if (!m)
    a +=
      r(w - 138, 22, 112, 33, '#E2F6F0', 16) +
      center(
        w - 82,
        44,
        yes ? 'Scheduled' : done ? 'Active' : verified ? 'Approved' : 'In review',
        14,
        teal,
        700,
      );
  const steps = [
    ['Application received', shortDate(d.app.created)],
    [
      verified ? 'Documents verified' : 'Documents required',
      verified ? shortDate(d.app.approved) : 'Awaiting verification',
    ],
    [
      done ? 'Visit complete' : yes ? 'Visit scheduled' : 'Choose a visit time',
      done
        ? 'Technician step complete'
        : yes
          ? slot(d) + '   ·   ' + slotTime(d)
          : verified
            ? 'Ready to book'
            : 'After document verification',
    ],
    [
      done ? 'Activated' : 'Activation pending',
      done ? 'Simulated fiber connection' : 'After the technician’s visit',
    ],
  ];
  steps.forEach(([s, l], i) => {
    const y = 95 + 79 * i;
    if (i < 3)
      a += p(
        'M44 ' + (y + 18) + 'v43',
        i < 2 ? '#8AD8C3' : '#DDE4EB',
        2.5,
        i === 2 ? 'stroke-dasharray="5 5"' : '',
      );
    if (done || i < (verified ? 2 : 1))
      a += circ(44, y, 15, teal) + ic('check', 35, y - 9, 18, white, 2.5);
    else if (i === (verified ? 2 : 1))
      a += circ(44, y, 20, '#E5F7F2') + circ(44, y, 12, white, teal, 2) + circ(44, y, 6, teal);
    else a += circ(44, y, 14, faint, '#D5DEE7', 2);
    a +=
      t(78, y + 4, s, 17, i === 2 ? teal : i === 3 ? slate : navy, 700, 'start', -0.34) +
      t(78, y + 29, l, m ? 14 : 15, slate, 400, 'start', -0.2);
  });
  return a;
}
function appointment(d, m) {
  const w = m ? 410 : 514,
    yes = d.visit >= 0;
  let a = card(0, 0, w, 291) + t(25, 44, 'Technician visit', 21, navy, 700, 'start', -0.6);
  a +=
    badge(25, 70, 'calendar', purple, '#F1EDFF') +
    t(82, 86, d.stage === 'active' ? 'Visit completed' : slot(d), 16.5, navy, 700, 'start', -0.25) +
    t(
      82,
      111,
      d.stage === 'active'
        ? 'Pilot activation'
        : d.app.approved
          ? slotTime(d) + '  ·  PKT'
          : 'Awaiting verification',
      15,
      slate,
    );
  a +=
    badge(25, 143, 'pin', teal, mint) +
    t(82, 160, cut(d.street, m ? 26 : 35), 16.5, navy, 700, 'start', -0.25) +
    t(82, 185, addr(d), 15, slate);
  if (d.stage === 'active') a += btn(25, 219, w - 50, 'Ask the assistant', 'page0', true, 46);
  else if (!d.app.approved) a += btn(25, 219, w - 50, 'Review documents', 'docs', true, 46);
  else
    a += btn(
      25,
      219,
      yes ? (w - 65) / 2 : w - 50,
      yes ? 'Reschedule' : 'Schedule visit',
      'reschedule',
      true,
      46,
    );
  if (yes) a += btn(w / 2 + 7.5, 219, (w - 65) / 2, 'Cancel visit', 'cancel', false, 46);
  return a;
}
function connection(d, m) {
  let c = heading(
    m,
    'My Connection',
    (d.app ? 'Application ' + d.application_id : 'New connection') + '   ·   ' + addr(d),
  );
  if (!d.app) {
    const width = m ? 410 : 550;
    return (
      c +
      g(
        m ? 20 : 166,
        m ? 265 : 235,
        card(0, 0, width, 252) +
          t(25, 48, 'Get connected', 24, navy, 700) +
          t(25, 88, 'Choose a plan and review your costs.', 17, slate) +
          btn(25, 118, width - 50, 'Compare plans', 'plans', true) +
          btn(25, 175, width - 50, 'Check coverage', 'coverage'),
      )
    );
  }
  c += g(m ? 20 : 166, m ? 265 : 235, planCard(d, m));
  c += g(m ? 20 : 166, m ? 532 : 503, appointment(d, m));
  c += g(m ? 20 : 702, m ? 844 : 235, progress(d, m));
  const w = m ? 410 : 550;
  let a =
    card(0, 0, w, 143) +
    t(25, 39, 'Before your visit', 20, navy, 700, 'start', -0.6) +
    t(25, 68, 'Keep your ID ready and arrange access to', 15.5, slate) +
    t(25, 90, 'the building’s fiber cabinet.', 15.5, slate);
  a += hit(
    'docs',
    'Review documents',
    r(15, 100, 210, 37, 'none') + t(25, 123, 'Review documents', 15.5, teal, 700),
  );
  return c + g(m ? 20 : 702, m ? 1259 : 651, a);
}
function person(d, m) {
  const w = m ? 410 : 516;
  let a = card(0, 0, w, 382);
  a +=
    circ(65, 66, 39, '#D7F3ED') +
    center(65, 74, initials(d), 25, teal, 700) +
    t(123, 62, cut(d.name, m ? 13 : 21), 21, navy, 700, 'start', -0.6) +
    t(123, 87, 'Customer ' + d.customer, 14.5, slate);
  a += edit(w - 79, 53, 'editInfo');
  a += p('M26 129H' + (w - 26), line);
  [
    ['mail', 'Email address', d.email],
    ['phone', 'Mobile number', d.phone],
    ['globe', 'Time zone', 'Pakistan Standard Time (UTC+5)'],
  ].forEach(([ico, k, v], i) => {
    const y = 156 + i * 76;
    a +=
      badge(26, y, ico, slate, '#F1F5F8', 40) +
      t(83, y + 11, k, 14.5, slate) +
      t(83, y + 37, cut(v, m ? 28 : 41), 16.5, navy, 400, 'start', -0.33);
  });
  return a;
}
function prefs(d, m) {
  const w = m ? 410 : 546;
  let a = card(0, 0, w, 262) + t(25, 44, 'Notification preferences', 21, navy, 700, 'start', -0.7);
  const rows = [
    ['sms', 'SMS reminders'],
    ['mail', 'Email updates'],
    ['alerts', 'Plan offers'],
  ];
  rows.forEach(([key, label], i) => {
    const y = 92 + i * 61;
    a += hit(
      'pref' + key,
      label,
      r(15, y - 26, w - 30, 52, white, 10) +
        t(25, y + 6, label, 16, dark) +
        r(w - 77, y - 14, 51, 28, d[key] ? teal : '#CBD6E0', 14) +
        circ(w - (d[key] ? 40 : 62), y, 10.6, white),
      'aria-pressed="' + d[key] + '"',
    );
    if (i < 2) a += p('M25 ' + (y + 30) + 'H' + (w - 25), line);
  });
  return a;
}
function address(d, m) {
  const w = m ? 410 : 546;
  return (
    card(0, 0, w, 275) +
    t(25, 44, 'Service address', 21, navy, 700, 'start', -0.66) +
    edit(w - 77, 28, 'editAddr') +
    g(25, 67, streetMap('address', w - 50, 118, areas[d.area][0])) +
    badge(25, 207, 'home', teal, mint) +
    t(82, 222, cut(d.street, m ? 26 : 35), 16.5, navy, 700, 'start', -0.34) +
    t(82, 247, addr(d), 15, slate)
  );
}
function profilePage(d, m) {
  const w = m ? 410 : 516;
  let c = heading(m, 'My Profile', 'Manage your contact details and preferences.');
  c += g(m ? 20 : 166, m ? 265 : 235, person(d, m));
  c += g(m ? 20 : 704, m ? 668 : 235, address(d, m));
  c += g(m ? 20 : 704, m ? 964 : 532, prefs(d, m));
  const z =
    card(0, 0, w, 155, 20, '#EFF9F7') +
    badge(25, 24, 'shield', teal, '#D7F3EA') +
    t(80, 42, 'Your privacy', 19, navy, 700, 'start', -0.48) +
    t(80, 66, 'Your profile is saved privately.', 15.5, slate) +
    btn(25, 88, m ? 180 : 190, 'Clear chat view', 'reset') +
    btn(m ? 219 : 231, 88, m ? 162 : 145, 'Log out', 'logout');
  return c + g(m ? 20 : 166, m ? 1247 : 639, z);
}
export function render(page, d, mobile = false) {
  const m = mobile,
    w = m ? 450 : 1440,
    h = m ? [1012, 1460, 1460][page] : [882, 867, 867][page];
  const c =
    backdrop(w, h, page === 0) +
    top(d, page, m) +
    [launcher, connection, profilePage][page](d, m) +
    footer(w, h - 25);
  return svg(w, h, c, pages[page]);
}
