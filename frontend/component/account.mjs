// Shared starter code | Reviewer: Iftikhar. Coordinate interface changes before editing.
import { logo, orb, g, svg, p, esc, circ, repeat, ic } from './art.mjs';

const byId = (id) => document.getElementById(id);
const main = document.querySelector('main');
const symbols = {
  eye: 'M2 12Q12 -3 22 12Q12 27 2 12ZM15 12a3 3 0 1 1-6 0a3 3 0 1 1 6 0',
  hidden: 'M3 3l18 18M2 12q2-3 5-5M10 5q6-2 12 7l-3 4M15 18q-7 3-13-6',
  lock: 'M5 10h14v11H5zM8 10V7a4 4 0 1 1 8 0v3M12 14v3',
  next: 'M4 12h16M14 6l6 6-6 6',
  back: 'M20 12H4M10 6l-6 6 6 6',
};
const icon = (name) =>
  '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true">' +
  (symbols[name] ? p(symbols[name], 'currentColor', 1.8) : ic(name, 0, 0, 24, 'currentColor')) +
  '</svg>';
function hero() {
  const waves = repeat(39, (_, t) =>
    p(
      'M-8 ' +
        (140 + t * 80) +
        ' C 158 ' +
        (10 + 330 * t) +
        ' 290 ' +
        (346 - 320 * t) +
        ' 518 ' +
        (90 + 137 * t),
      'url(#wave)',
      1.2,
      'opacity=".75"',
    ),
  );
  const rings = [111, 141, 171]
    .map((r, i) => circ(250, 161, r, 'none', '#fff', 1.2, 0.76 - i * 0.16))
    .join('');
  const lights = [
    [175, 79],
    [388, 130],
    [138, 268],
    [313, 253],
  ]
    .map(([x, y]) => circ(x, y, 6, '#fff') + circ(x, y, 3, '#48c7be'))
    .join('');
  return svg(500, 322, rings + waves + lights + g(150, 61, orb(), 1.25), 'ConnectCare assistant');
}
function shell(contents) {
  main.className = 'account';
  main.setAttribute('aria-label', 'ConnectCare account');
  main.innerHTML =
    '<section class="access">' +
    '<div class="brand-pane"><div class="brand-logo">' +
    svg(198, 40, logo(), 'ConnectCare') +
    '</div>' +
    '<div aria-hidden="true" class="brand-orb">' +
    hero() +
    '</div>' +
    '<div class="brand-copy"><h2>Your connection,<br><span>simplified.</span></h2><p>Check fiber coverage, compare plans and book your installation with your AI assistant.</p></div></div>' +
    '<div class="form-pane">' +
    contents +
    '</div></section>';
}
function field(key, title, example, kind, attrs = '', symbol = 'user') {
  return (
    '<label class="credential" for="ac-' +
    key +
    '">' +
    title +
    '</label><div class="entry-box">' +
    icon(symbol) +
    '<input name="' +
    key +
    '" id="ac-' +
    key +
    '" type="' +
    kind +
    '" required placeholder="' +
    example +
    '" ' +
    attrs +
    '>' +
    (key === 'password'
      ? '<button type="button" class="reveal-pass" aria-label="Show password">' +
        icon('eye') +
        '</button>'
      : '') +
    '</div>'
  );
}
export function unavailable(message, retry) {
  shell(
    '<h1>Can’t open ConnectCare</h1><p class="account-note">' +
      esc(message) +
      '</p><button class="continue" type="button">Try again</button>',
  );
  main.querySelector('button').onclick = retry;
}
export function accountScreen(areas, submit, message = '', signup = false) {
  const title = signup ? 'Create your account' : 'Welcome back';
  document.title = title + ' | ConnectCare Lite';
  const btnText = signup ? 'Continue' : 'Sign in';
  const intro = signup
    ? 'Start with your sign-in details.'
    : 'Sign in to manage your internet connection.';
  const fields =
    (signup
      ? field(
          'name',
          'Full name',
          'Your full name',
          'text',
          'autocomplete="name" minlength="2" maxlength="38"',
        )
      : '') +
    field(
      'email',
      'Email address',
      'you@example.com',
      'email',
      'autocomplete="username" maxlength="254"',
      'mail',
    ) +
    field(
      'password',
      'Password',
      signup ? 'Create a password' : 'Enter your password',
      'password',
      'autocomplete="' +
        (signup ? 'new-password' : 'current-password') +
        '" minlength="' +
        (signup ? 15 : 1) +
        '" maxlength="128"',
      'lock',
    ) +
    (signup ? '<span class="hint">Use 15 or more characters. A passphrase works well.</span>' : '');
  const location = signup
    ? '<fieldset id="install" hidden disabled>' +
      field(
        'phone',
        'Mobile number',
        '+92 300 123 4567',
        'tel',
        'minlength="8" maxlength="20" autocomplete="tel"',
        'phone',
      ) +
      '<label class="credential" for="ac-area">Service area</label><div class="entry-box">' +
      icon('pin') +
      '<select name="area" id="ac-area" required><option value="">Choose an area in Lahore</option>' +
      areas.map((a) => '<option value="' + esc(a) + '">' + esc(a) + ', Lahore</option>').join('') +
      '</select></div>' +
      field(
        'street',
        'Street address',
        'House, building and street',
        'text',
        'minlength="3" maxlength="40" autocomplete="street-address"',
        'home',
      ) +
      '</fieldset>'
    : '';
  shell(
    '<div class="access-inner">' +
      (signup
        ? '<div class="steps"><button id="stepBack" type="button" hidden>' +
          icon('back') +
          ' Back</button><span id="stepText">Step 1 of 2</span></div>'
        : '') +
      '<h1 id="accessTitle">' +
      title +
      '</h1><p class="account-note">' +
      intro +
      '</p>' +
      '<form method="post" id="accessForm"><fieldset id="signInFields">' +
      fields +
      '</fieldset>' +
      location +
      '<div id="accountStatus" role="status" aria-live="polite"></div>' +
      '<button class="continue" type="submit">' +
      btnText +
      icon('next') +
      '</button></form>' +
      '<div class="mode-switch">' +
      (signup ? 'Already have an account?' : 'New to ConnectCare?') +
      ' <button type="button" id="switchMode">' +
      (signup ? 'Sign in' : 'Create account') +
      '</button></div></div>',
  );
  const form = byId('accessForm'),
    status = byId('accountStatus'),
    button = form.querySelector('.continue'),
    pwd = byId('ac-password');
  let second = false;
  status.textContent = message;
  const eye = form.querySelector('.reveal-pass');
  eye.onclick = () => {
    const show = pwd.type === 'password';
    pwd.type = show ? 'text' : 'password';
    eye.setAttribute('aria-label', show ? 'Hide password' : 'Show password');
    eye.innerHTML = icon(show ? 'hidden' : 'eye');
    pwd.focus();
  };
  byId('switchMode').onclick = () => accountScreen(areas, submit, '', !signup);
  function changeStep(next) {
    second = next;
    byId('signInFields').hidden = next;
    byId('signInFields').disabled = next;
    byId('install').hidden = !next;
    byId('install').disabled = !next;
    byId('stepBack').hidden = !next;
    byId('accessTitle').textContent = next ? 'Where do you need fiber?' : title;
    main.querySelector('.account-note').textContent = next
      ? 'Use a sample address for this pilot.'
      : intro;
    byId('stepText').textContent = next ? 'Step 2 of 2' : 'Step 1 of 2';
    button.innerHTML = (next ? 'Create account' : btnText) + icon('next');
    status.textContent = '';
    byId(next ? 'ac-phone' : 'ac-name').focus({ preventScroll: true });
  }
  if (signup) byId('stepBack').onclick = () => changeStep(false);
  form.onsubmit = async (event) => {
    event.preventDefault();
    if (button.disabled) return;
    if (signup && !second) {
      pwd.type = 'password';
      eye.setAttribute('aria-label', 'Show password');
      eye.innerHTML = icon('eye');
      changeStep(true);
      return;
    }
    const data = { email: byId('ac-email').value.trim(), password: pwd.value };
    if (signup)
      for (const key of ['name', 'street', 'area', 'phone']) data[key] = byId('ac-' + key).value.trim();
    const initial = button.innerHTML;
    status.textContent = '';
    button.textContent = signup ? 'Creating account…' : 'Signing in…';
    for (const b of main.querySelectorAll('button')) b.disabled = true;
    try {
      await submit(signup ? 'register' : 'login', data);
    } catch (e) {
      if (!form.isConnected) return;
      for (const b of main.querySelectorAll('button')) b.disabled = false;
      button.innerHTML = initial;
      if (signup && (e.status === 409 || /email|password|full name/i.test(e.message))) changeStep(false);
      if (!signup) pwd.value = '';
      status.className = 'bad';
      status.textContent = e.message;
    }
  };
}
