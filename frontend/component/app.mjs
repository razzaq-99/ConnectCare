// Shared starter code | Reviewer: Iftikhar. Coordinate interface changes before editing.
import { render, pages, areas, hydrate, plans, slots, fmt, addr, slot, slotTime } from './screens.mjs';
import { esc, svg, streetMap, ic } from './art.mjs';
const $ = (s) => document.getElementById(s),
  main = document.querySelector('main'),
  modal = $('modal'),
  body = $('body'),
  mobile = matchMedia('(max-width:1020px)');
import { attach, request, signOut, loginEmail } from './bridge.mjs';
let state,
  conversation,
  d,
  stage = 0,
  draft = '',
  timer,
  thread = [],
  lastUpdate = '',
  selectedArea = 0;
function draw() {
  main.className = '';
  document.title = pages[stage] + ' | ConnectCare Lite';
  main.setAttribute('aria-label', pages[stage]);
  main.innerHTML = render(stage, d, mobile.matches);
  if (stage === 0) {
    const text = document.createElement('textarea');
    text.id = 'message';
    text.rows = 2;
    text.maxLength = 400;
    text.placeholder = mobile.matches
      ? 'Ask about your internet…'
      : 'Ask about your plan, coverage or installation…';
    text.setAttribute('aria-label', 'Ask ConnectCare');
    text.value = draft;
    text.oninput = () => (draft = text.value);
    text.onkeydown = (e) => {
      if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) {
        e.preventDefault();
        safe(send());
      }
    };
    main.append(text);
  }
}
const b = (id, label, c = 'primary wide') =>
  '<button type="button" data-act="' + id + '" class="' + c + '">' + label + '</button>';
const note = (s) => '<p class="sublabel">' + esc(s) + '</p>';
const hint = (s, no = false) => '<div class="info' + (no ? ' warn' : '') + '">' + esc(s) + '</div>';
const fields = (rows) =>
  '<dl>' +
  rows.map(([a, b]) => '<div><dt>' + esc(a) + '</dt><dd>' + esc(b) + '</dd></div>').join('') +
  '</dl>';
function show(title, html) {
  $('title').textContent = title;
  body.innerHTML = html;
  if (!modal.open) modal.showModal();
  modal.scrollTop = 0;
  $('close').focus({ preventScroll: true });
}
function toast(s) {
  clearTimeout(timer);
  $('toast').hidden = false;
  $('toast').textContent = s;
  timer = setTimeout(() => ($('toast').hidden = true), 2600);
}
$('close').onclick = () => modal.close();
modal.addEventListener('click', (e) => {
  if (e.target !== modal) return;
  const z = modal.getBoundingClientRect();
  if (e.clientX < z.left || e.clientX > z.right || e.clientY < z.top || e.clientY > z.bottom)
    modal.close();
});
function go(n) {
  modal.close();
  stage = n;
  draw();
  window.scrollTo(0, 0);
}
const options = (n) =>
  areas
    .map(
      ([area], i) =>
        '<option value="' + i + '" ' + (i === n ? 'selected' : '') + '>' + area + ', Lahore</option>',
    )
    .join('');
const picker = (n) => '<label>Service area<select id="where">' + options(n) + '</select></label>';
function safe(p) {
  Promise.resolve(p).catch((e) => {
    if (!d) return;
    if (modal.open) {
      const msg = document.createElement('div');
      msg.className = 'info warn';
      msg.setAttribute('role', 'alert');
      msg.textContent = e.message;
      body.prepend(msg);
      modal.scrollTop = 0;
      const sendButton = $('follow')?.querySelector('button');
      if (sendButton) sendButton.disabled = false;
    } else toast(e.message);
  });
}
function update(text) {
  lastUpdate = text;
  d.seen = false;
  modal.close();
  draw();
  toast(text);
}
const run = (name, args = {}) => request('tools', { name, arguments: args });
const fmtSlot = (v) => (v ? v.day + ', ' + v.date + ' · ' + v.time + ' PKT' : 'None');
const money = (q) =>
  fields([
    ['Monthly service', fmt(q.monthly_pkr)],
    ['Installation', fmt(q.installation_pkr)],
    ['Router', fmt(q.router_pkr)],
    ['Promotion', '−' + fmt(q.discount_pkr)],
    ['Initial total', fmt(q.initial_pkr)],
  ]);
async function coverage(i = d.lookup ?? d.area) {
  selectedArea = i;
  const name = areas[i][0];
  const v = await request('coverage', { city: 'Lahore', area: name });
  const result = v.survey_required
    ? 'This area requires a site survey.'
    : v.free_ports
      ? 'Fiber available in ' +
        name +
        '. Up to ' +
        v.max_mbps +
        ' Mbps with ' +
        v.free_ports +
        ' free ports.'
      : 'All ports are in use. Check another area or try later.';
  show(
    'Check coverage',
    note('Check a Lahore service area without changing your saved address.') +
      picker(i) +
      svg(480, 152, streetMap('previewmap', 480, 152, name), 'Illustrative map of ' + name) +
      hint(result, v.survey_required || !v.free_ports) +
      (state.geo
        ? b('geo', 'Verify area with Geoapify', 'wide') + '<div id="geo"></div>'
        : note('Illustrative map · ISP test inventory')) +
      b('choose', 'Use this area in chat') +
      b('plans', 'Compare plans', 'wide'),
  );
  $('where').onchange = (e) => safe(coverage(+e.target.value));
}
function compare() {
  const [area, ports, max, survey] = areas[d.area];
  show(
    'Compare fiber plans',
    note('Monthly rates for your service address in ' + area + '.') +
      state.quotes
        .map((q, i) =>
          q.speed_mbps > max
            ? ''
            : b(
                'quote' + i,
                '<span><b>' +
                  esc(q.name) +
                  '</b><small>' +
                  q.speed_mbps +
                  ' Mbps' +
                  (q.package_id === d.app?.quote.package_id ? ' · Your plan' : '') +
                  '</small></span><span class="itemprice">' +
                  fmt(q.monthly_pkr) +
                  '/mo</span>',
                'row',
              ),
        )
        .join('') +
      hint(
        survey
          ? 'A survey is required.'
          : !ports
            ? 'All ports in use.'
            : 'Select a plan to review the initial cost.',
        survey || !ports,
      ),
  );
}
function quote(q, i) {
  const disabled = d.app || areas[d.area][3] || !areas[d.area][1];
  show(
    q.name + ' · ' + q.speed_mbps + ' Mbps',
    money(q) +
      note('The initial total includes the first month, installation and equipment after discount.') +
      (!disabled
        ? b('apply' + i, 'Review application')
        : d.app
          ? note('Your current application is already on file.')
          : note('New applications are unavailable here.')) +
      b('plans', 'Compare plans', 'wide'),
  );
}
function visit() {
  if (!d.app) return compare();
  if (d.stage === 'documents') return documents();
  if (d.stage === 'active') return go(1);
  const ok = d.visit >= 0;
  show(
    ok ? 'Manage your visit' : 'Schedule a technician',
    fields([
      ['Application', d.application_id],
      ['Date', slot(d)],
      ['Time', ok ? slotTime(d) + ' PKT' : 'Pending'],
      ['Location', addr(d)],
    ]) +
      b('reschedule', ok ? 'Reschedule visit' : 'Select a time') +
      (ok ? b('cancel', 'Cancel visit', 'wide red') : '') +
      b('page1', 'View My Connection', 'wide flat'),
  );
}
let available = [];
async function schedule() {
  const r = await run('get_available_slots', { application_id: d.application_id });
  available = r.result.slots;
  show(
    'Select a visit time',
    note(
      'Times are in Pakistan Standard Time. Your current visit stays in place until you confirm a change.',
    ) +
      (d.app.visit ? hint('Current · ' + fmtSlot(d.app.visit)) : '') +
      (available.length
        ? available
            .map((v, i) =>
              b(
                'time' + i,
                '<span><b>' +
                  esc(v.day + ', ' + v.date) +
                  '</b><small>' +
                  esc(v.time) +
                  ' PKT</small></span><span>Select</span>',
                'row',
              ),
            )
            .join('')
        : note('No open times. Please check again later.')),
  );
}
async function documents() {
  if (!d.app)
    return show(
      'Your documents',
      note('Choose a package first. Your checklist will appear after submission.') +
        b('plans', 'Compare plans'),
    );
  const { result: r } = await run('get_document_checklist', { application_id: d.application_id });
  show(
    'Your documents',
    hint(r.next) +
      r.documents
        .map((o) => '<div class="entry">' + esc(o.name) + '<b>' + esc(o.state) + '</b></div>')
        .join('') +
      note('Keep your original ID ready. Do not enter documents or ID numbers in this pilot.') +
      b('page1', 'View My Connection'),
  );
}
async function save(patch) {
  await request('profile', { ...patch, version: d.version });
  update('Profile updated.');
}
function editPerson() {
  show(
    'Edit contact details',
    note(
      'Your sign-in email is ' +
        loginEmail() +
        '. Editing the contact address below keeps your sign-in email unchanged.',
    ) +
      '<form id="person"><label>Full name<input id="full" minlength="2" maxlength="38" required value="' +
      esc(d.name) +
      '"></label><label>Contact email<input type="email" maxlength="254" id="email" required value="' +
      esc(d.email) +
      '"></label><label>Mobile number<input type="tel" maxlength="20" minlength="8" required id="phone" value="' +
      esc(d.phone) +
      '"></label><button class="wide primary">Save changes</button></form>',
  );
  $('person').onsubmit = (e) => {
    e.preventDefault();
    safe(save({ name: $('full').value, email: $('email').value, phone: $('phone').value }));
  };
}
function editAddress() {
  if (d.app)
    return show(
      'Service address',
      fields([
        ['Street', d.street],
        ['Area', addr(d)],
      ]) +
        note('This address is attached to your installation. Contact support to relocate it.') +
        b('coverage', 'Check another area'),
    );
  show(
    'Edit service address',
    note('Use a fictional address. Your quote will use the selected service area.') +
      '<form id="address"><label>Street and building<input id="street" maxlength="40" minlength="3" required value="' +
      esc(d.street) +
      '"></label>' +
      picker(d.area) +
      '<button class="wide primary">Save address</button></form>',
  );
  $('address').onsubmit = (e) => {
    e.preventDefault();
    delete d.lookup;
    safe(save({ area: areas[+$('where').value][0], street: $('street').value }));
  };
}
let review;
function reviewCard(item) {
  review = item;
  const a = item.details;
  const labels = {
    create_connection_application: 'Submit application',
    cancel_installation: 'Cancel visit',
    schedule_installation: 'Schedule visit',
    reschedule_installation: 'Reschedule visit',
  };
  const rows = [['Address', a.street + ', ' + a.area]];
  if (a.application_id) rows.unshift(['Application', a.application_id]);
  if (a.booking_id) rows.push(['Booking', a.booking_id]);
  if (a.current) rows.push(['Current visit', fmtSlot(a.current)]);
  if (a.proposed) rows.push(['New visit', fmtSlot(a.proposed)]);
  if (a.reason) rows.push(['Reason', a.reason]);
  if (a.quote) rows.push(['Plan', a.quote.name]);
  const cancel = item.operation === 'cancel_installation';
  show(
    labels[item.operation] + '?',
    fields(rows) +
      (a.quote ? money(a.quote) : '') +
      note(
        cancel
          ? 'Your application stays open. The slot and port will be released.'
          : 'This review expires in 10 minutes. No payment is taken.',
      ) +
      b(
        'accept',
        cancel ? 'Confirm cancellation' : a.quote ? 'Submit application' : 'Confirm visit',
        cancel ? 'wide red' : 'primary wide',
      ) +
      b('decline', 'Go back without saving', 'wide'),
  );
}
async function decide(accept) {
  const r = await request('review', { id: review.id, accept });
  review.closed = true;
  const text =
    r.status === 'declined'
      ? 'No changes made.'
      : r.operation === 'cancel_installation'
        ? 'Visit cancelled.'
        : r.visit
          ? 'Visit booked · ' + fmtSlot(r.visit)
          : 'Application ' + r.application_id + ' submitted.';
  if (thread.length) thread.push({ answer: text });
  update(text);
}
async function propose(name, args) {
  const r = await run(name, args);
  if (r.reviews?.length) reviewCard(r.reviews[0]);
}
const actions = {
  plans: 'Compare plans',
  coverage: 'Check coverage',
  reschedule: 'See available times',
  docs: 'View checklist',
  page2: 'My Profile',
  page1: 'My Connection',
  visit: 'Manage visit',
};
function chat(pending = false) {
  const intro =
    state.mode === 'foundry' ? 'Microsoft Foundry · Test account' : 'Local demo · Scripted responses';
  show(
    'AI Assistant',
    note(intro) +
      '<div id="chat" role="log">' +
      thread
        .map(
          (m, i) =>
            (m.q ? '<div class="bubble user">' + esc(m.q) + '</div>' : '') +
            '<div class="bubble">' +
            esc(m.answer) +
            (Object.hasOwn(actions, m.action) ? b(m.action, actions[m.action], '') : '') +
            (m.reviews || [])
              .map((r, j) => (r.closed ? '' : b('review-' + i + '-' + j, 'Review change', '')))
              .join('') +
            (m.citations?.length ? '<small>' + esc(m.citations.join(' · ')) + '</small>' : '') +
            (m.trace
              ? '<details><summary>Activity · ' +
                m.elapsed_ms +
                ' ms</summary>' +
                esc(m.calls.join(' → ')) +
                '<br>' +
                esc(m.trace) +
                (m.tokens ? ' · ' + m.tokens + ' tokens' : '') +
                '</details>'
              : '') +
            '</div>',
        )
        .join('') +
      '</div><form id="follow"><input placeholder="Ask a follow-up…" aria-label="Ask a follow-up" id="next" required maxlength="1200" autocomplete="off"><button class="primary" ' +
      (pending ? 'disabled' : '') +
      '>Send</button></form><div class="tabs">' +
      b('plans', 'Plans', '') +
      b('docs', 'Documents', '') +
      b('visit', 'Visit', '') +
      '</div>',
  );
  $('chat').scrollTop = $('chat').scrollHeight;
  $('follow').onsubmit = (e) => {
    e.preventDefault();
    if (!pending) safe(send($('next').value));
  };
}
async function send(value = draft) {
  const q = value.trim();
  if (!q) {
    if (thread.length) return chat();
    $('message').focus();
    toast('Try asking “When is my visit?”');
    return;
  }
  const item = { q, answer: 'Checking…' };
  thread.push(item);
  draft = '';
  $('message').value = '';
  chat(true);
  try {
    const r = await request('chat', { text: q, conversation, area: areas[d.lookup ?? d.area][0] });
    conversation = r.conversation;
    Object.assign(item, r);
  } catch (e) {
    item.answer = e.message;
  }
  if (!d) return;
  if (modal.open && $('chat')) {
    chat();
    $('next').focus();
  } else toast('Open the assistant to see your reply.');
}
async function action(id) {
  if (document.body.hasAttribute('aria-busy')) return;
  const n = +id.replace(/\D/g, '');
  if (id.startsWith('page')) {
    if (n === 0 && stage === 0 && thread.length) return chat();
    return go(n);
  }
  if (id.startsWith('pref')) {
    const key = id.slice(4);
    return save({ [key]: !d[key] });
  }
  if (id.startsWith('quote')) return quote(state.quotes[n], n);
  if (id.startsWith('apply')) {
    const { package_id, quote_version, initial_pkr } = state.quotes[n];
    return propose('create_connection_application', {
      address_id: d.address_id,
      package_id,
      quote_version,
      initial_pkr,
    });
  }
  if (id.startsWith('review-')) {
    const [, i, j] = id.split('-');
    return reviewCard(thread[i].reviews[j]);
  }
  const v = d.app?.visit;
  if (id.startsWith('time')) {
    const slot_id = available[n].slot_id;
    return v
      ? propose('reschedule_installation', { booking_id: v.booking_id, version: v.version, slot_id })
      : propose('schedule_installation', {
          application_id: d.application_id,
          version: d.app.version,
          slot_id,
        });
  }
  switch (id) {
    case 'accept':
      return decide(true);
    case 'decline':
      return decide(false);
    case 'loc':
    case 'coverage':
      return coverage();
    case 'geo': {
      const loc = await request('lookup', { area: areas[selectedArea][0] });
      if ($('geo'))
        $('geo').textContent =
          'Geoapify · ' + loc.label + ' (' + loc.lat.toFixed(4) + ', ' + loc.lon.toFixed(4) + ')';
      return;
    }
    case 'choose':
      d.lookup = selectedArea;
      return update('Chat location updated. Your saved address is unchanged.');
    case 'notify':
      await request('load');
      d.seen = true;
      draw();
      return show(
        'Notifications',
        hint(lastUpdate || 'Your connection status is up to date.') +
          note((d.application_id || 'New customer') + ' · ' + addr(d)) +
          b('page1', 'View connection'),
      );
    case 'send':
      return send();
    case 'docs':
      return documents();
    case 'price':
      return quote(d.app.quote, d.plan);
    case 'plans':
      return compare();
    case 'visit':
      return visit();
    case 'reschedule':
      return schedule();
    case 'cancel':
      if (!v) return visit();
      return propose('cancel_installation', {
        booking_id: v.booking_id,
        version: v.version,
        reason: 'Customer request',
      });
    case 'editInfo':
      return editPerson();
    case 'editAddr':
      return editAddress();
    case 'logout':
      return signOut();
    case 'reset':
      return show(
        'Clear chat view?',
        note(
          'Start a new conversation. This only clears your screen. Test records and server history remain saved.',
        ) +
          b('clear', 'Clear chat view') +
          b('dismiss', 'Keep conversation', 'wide'),
      );
    case 'dismiss':
      modal.close();
      return;
    case 'clear':
      conversation = undefined;
      thread = [];
      draft = '';
      go(0);
      return;
  }
}
document.addEventListener('click', (e) => {
  const target = e.target.closest('[data-act]');
  if (target) safe(action(target.dataset.act));
});
document.addEventListener('keydown', (e) => {
  const target = e.target.closest('g[data-act]');
  if (target && (e.key === 'Enter' || e.key === ' ')) {
    e.preventDefault();
    safe(action(target.dataset.act));
  }
});
mobile.addEventListener('change', () => {
  if (d) draw();
});
attach(
  (data) => {
    const previous = d;
    state = data;
    d = hydrate(data);
    if (previous) {
      d.lookup = previous.lookup;
      d.seen = previous.seen;
    }
    draw();
  },
  () => {
    clearTimeout(timer);
    modal.close();
    body.replaceChildren();
    main.replaceChildren();
    main.className = 'account';
    $('toast').hidden = true;
    $('toast').textContent = '';
    state = conversation = d = review = undefined;
    areas.length = plans.length = slots.length = 0;
    available = [];
    thread = [];
    draft = '';
    lastUpdate = '';
    stage = 0;
    selectedArea = 0;
    window.scrollTo(0, 0);
  },
);
