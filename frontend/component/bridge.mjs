// Owner: Iftikhar | Branch: feature/auth-ui-evaluation
// Agent: cc-iftikhar-dev | Test: python -m scripts.team test iftikhar
// Work on the TODOs below. Keep the public interface and the owner header.
// Streamlit supplies the same-origin path. Only the browser cookie jar holds the JWT.
import { accountScreen, unavailable } from './account.mjs';

const post = (type, fields = {}) =>
  parent.postMessage({ isStreamlitMessage: true, type, ...fields }, location.origin);
let root,
  display,
  clear,
  account,
  expiry,
  busy = false,
  epoch = 0;
const channel =
  typeof BroadcastChannel === 'function' ? new BroadcastChannel('connectcare:identity') : null;

async function fetchJSON(path, method = 'GET', values = {}, withView = true) {
  const url = new URL(root + path, location.origin);
  if (method === 'GET') url.search = new URLSearchParams(values);
  const headers = { 'X-ConnectCare': '1' };
  if (withView && account?.view) headers['X-CC-View'] = account.view;
  const options = { method, headers, credentials: 'same-origin', cache: 'no-store', redirect: 'error' };
  if (method !== 'GET') {
    headers['Content-Type'] = 'application/json';
    options.body = JSON.stringify(values);
  }
  let response;
  try {
    response = await fetch(url, options);
  } catch {
    throw new Error('Could not reach ConnectCare. Check your connection and try again.');
  }
  const result = await response.json().catch(() => ({}));
  if (!response.ok) {
    const e = new Error(
      typeof result.detail === 'string' ? result.detail : 'Request failed. Please try again.',
    );
    e.status = response.status;
    throw e;
  }
  return result;
}

function forget() {
  epoch++;
  clearTimeout(expiry);
  account = undefined;
  clear();
}
async function sessionScreen(message = '') {
  forget();
  const version = epoch;
  try {
    const status = await fetchJSON('/auth/session');
    if (version !== epoch) return;
    if (!status.customer) {
      accountScreen(status.areas, signIn, message);
      return;
    }
    account = status;
    const home = await fetchJSON('/me');
    if (version !== epoch) return;
    display(home);
    const check = () => sessionScreen('Your session ended. Sign in to continue.');
    expiry = setTimeout(
      check,
      Math.min(2147400000, Math.max(1500, status.expires * 1000 - Date.now() + 1000)),
    );
  } catch (e) {
    if (version === epoch) unavailable(e.message, () => sessionScreen());
  }
}
async function signIn(mode, data) {
  await fetchJSON('/auth/' + mode, 'POST', data, false);
  channel?.postMessage('changed');
  await sessionScreen('Enable cookies for ConnectCare and try again.');
}
// TODO(Iftikhar): Prevent repeated logout clicks while the first logout is pending.
// Restore the control after a network failure. Test retry, cross-tab logout and
// refresh on mobile and desktop. Leave the HttpOnly cookie handling on the server.
export async function signOut() {
  if (busy) return;
  await fetchJSON('/auth/logout', 'POST');
  channel?.postMessage('changed');
  await sessionScreen('You’ve signed out.');
}
export const loginEmail = () => account?.email || '';
export function attach(update, reset) {
  display = update;
  clear = reset;
  const resize = () =>
    post('streamlit:setFrameHeight', {
      height: Math.ceil(document.querySelector('main').getBoundingClientRect().height) || 600,
    });
  new ResizeObserver(resize).observe(document.querySelector('main'));
  window.addEventListener('message', (event) => {
    if (
      root ||
      event.source !== parent ||
      event.origin !== location.origin ||
      event.data?.type !== 'streamlit:render'
    )
      return;
    if (event.data.args.api !== '/api') return;
    root = '/api';
    sessionScreen();
  });
  if (channel)
    channel.onmessage = () => {
      if (root) sessionScreen();
    };
  const check = async () => {
    if (!root || document.hidden) return;
    const version = epoch;
    try {
      const status = await fetchJSON('/auth/session', 'GET', {}, false);
      if (version === epoch && status.view !== account?.view) await sessionScreen();
    } catch {
      /* Preserve an in-progress form during a transient network interruption. */
    }
  };
  document.addEventListener('visibilitychange', check);
  window.addEventListener('pageshow', (e) => {
    if (e.persisted) check();
  });
  post('streamlit:componentReady', { apiVersion: 1 });
  resize();
}
export async function request(op, payload = {}) {
  if (busy) throw new Error('Please wait for the current request.');
  if (!account) throw new Error('Please sign in again.');
  const version = epoch;
  const routes = {
    load: ['/me', 'GET'],
    profile: ['/me', 'PATCH'],
    lookup: ['/location', 'GET'],
    coverage: ['/coverage/check', 'GET'],
    tools: ['/tools', 'POST'],
    chat: ['/chat', 'POST'],
  };
  if (op === 'review' && /^[0-9a-f]{32}$/.test(payload.id)) {
    routes.review = ['/reviews/' + payload.id, 'POST'];
    payload = { accept: payload.accept };
  }
  const [path, method] = routes[op];
  busy = true;
  document.body.setAttribute('aria-busy', 'true');
  try {
    const response = await fetchJSON(path, method, payload);
    if (epoch !== version) throw new Error('Your session changed.');
    if (['review', 'profile', 'load', 'chat'].includes(op)) {
      const home = op === 'load' ? response : await fetchJSON('/me');
      if (epoch !== version) throw new Error('Your session changed.');
      display(home);
    }
    return response;
  } catch (e) {
    if (e.status === 401 && version === epoch) await sessionScreen('Please sign in again.');
    throw e;
  } finally {
    busy = false;
    document.body.removeAttribute('aria-busy');
  }
}
