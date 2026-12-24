// Shared starter code | Reviewer: Iftikhar. Coordinate interface changes before editing.
export const teal = '#007E74',
  navy = '#10243A',
  dark = '#243D52',
  slate = '#546980',
  line = '#DFE8EE',
  white = '#FFFFFF',
  faint = '#F6F9FC',
  grey = '#728399',
  mint = '#E0F6F1',
  blue = '#276DCF',
  purple = '#7154D9',
  orange = '#CC682C';
export const esc = (s) =>
  String(s)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
export const t = (x, y, s, size = 16, c = navy, weight = 400, anchor = 'start', sp = 0) =>
  `<text x="${x}" y="${y}" font-size="${size}" fill="${c}" font-weight="${weight}" text-anchor="${anchor}" letter-spacing="${sp}">${esc(s)}</text>`;
export const p = (d, c, w = 1, extra = '') =>
  `<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${extra}/>`;
export const shape = (d, c, op = 1) => `<path d="${d}" fill="${c}" opacity="${op}"/>`;
export const r = (x, y, w, h, c = white, rad = 16, stroke = 'none', sw = 1, op = 1) =>
  `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${c}" rx="${rad}" stroke="${stroke}" stroke-width="${sw}" opacity="${op}"/>`;
export const circ = (x, y, r, c, stroke = 'none', sw = 1, op = 1) =>
  `<circle cx="${x}" cy="${y}" r="${r}" fill="${c}" stroke="${stroke}" stroke-width="${sw}" opacity="${op}"/>`;
export const g = (x, y, s, scale = 1, attr = '') =>
  `<g transform="translate(${x} ${y}) scale(${scale})" ${attr}>${s}</g>`;
export const repeat = (n, cb) => Array.from({ length: n }, (_, i) => cb(i, i / (n - 1))).join('');
const stops = (a) =>
  a.map(([n, c, o = 1]) => `<stop offset="${n}" stop-color="${c}" stop-opacity="${o}"/>`).join('');
const grad = (id, a, end = '1 1', start = '0 0') =>
  `<linearGradient id="${id}" x1="${start.split(' ')[0]}" y1="${start.split(' ')[1]}" x2="${end.split(' ')[0]}" y2="${end.split(' ')[1]}">${stops(a)}</linearGradient>`;
const rad = (id, a, x = 0.5, y = 0.5, rr = 0.5) =>
  `<radialGradient id="${id}" cx="${x}" cy="${y}" r="${rr}">${stops(a)}</radialGradient>`;
export const defs = `<defs>
${grad(
  'back',
  [
    [0, '#F7FBFF'],
    [0.6, '#F8FBFD'],
    [1, '#F4F8FB'],
  ],
  '0 1',
)}
${rad('mist', [
  [0, '#D1F7EE', 0.95],
  [1, '#D7FDFB', 0],
])}
${rad('sky', [
  [0, '#DAE6FF', 0.8],
  [1, '#E1E8FF', 0],
])}
${grad(
  'wave',
  [
    [0, '#80BAE6', 0.5],
    [0.33, '#53D2C5', 0.16],
    [0.52, '#42BEDF', 0],
    [0.68, '#53D2C5', 0.25],
    [1, '#47C8C4', 0.68],
  ],
  '1 0',
)}
${grad('plan', [
  [0, '#0B3543'],
  [0.63, '#065D63'],
  [1, '#0E8D7C'],
])}
${grad('mintbg', [
  [0, '#EDF8F8'],
  [1, '#F6FBFF'],
])}
${grad('send', [
  [0, '#079688'],
  [1, '#006E67'],
])}
${grad(
  'frame',
  [
    [0, '#83DDD1'],
    [0.52, '#B6D6F1'],
    [1, '#9CB2EB'],
  ],
  '1 .6',
)}
${grad('pearl', [
  [0, '#F8FFFF'],
  [0.3, '#FEFFFF'],
  [0.8, '#E7F3F6'],
  [1, '#CCDFE5'],
])}
${grad(
  'side',
  [
    [0, '#A8C9CC'],
    [0.42, '#EDF9FB'],
    [0.7, '#CEE2E8'],
    [1, '#859FA7'],
  ],
  '1 0',
)}
${grad(
  'metal',
  [
    [0, '#DAE9ED'],
    [0.58, '#FBFFFF'],
    [1, '#ABBFC8'],
  ],
  '1 0',
)}
${rad(
  'bulb',
  [
    [0, '#E7FDFC'],
    [0.37, '#9FF3EC'],
    [0.66, '#5BD4ED'],
    [0.94, '#5188FA'],
    [1, '#AAFDF2'],
  ],
  0.43,
  0.43,
  0.66,
)}
${grad(
  'b1',
  [
    [0, '#9DFAFA'],
    [0.32, '#15CFB8'],
    [0.7, '#00ACBD'],
    [1, '#1E55C7'],
  ],
  '.4 1',
)}
${grad(
  'b2',
  [
    [0, '#405AFC'],
    [0.32, '#00BCF8'],
    [0.7, '#15E5C3'],
    [1, '#ACFFF8'],
  ],
  '1 0',
)}
${grad(
  'b3',
  [
    [0, '#0A91C8'],
    [0.34, '#465BE6'],
    [0.69, '#13DAED'],
    [1, '#B2FFDD'],
  ],
  '1 .1',
)}
${grad(
  'b4',
  [
    [0, '#8AC1FF', 0.4],
    [0.27, '#F9FFFF', 0.96],
    [0.47, '#E9F9FF', 0.92],
    [0.74, '#2CF2D8', 0.64],
    [1, '#00AD9B', 0.4],
  ],
  '1 0',
)}
${rad('aura', [
  [0, '#A5D9FF', 0.9],
  [0.55, '#87FFF5', 0.8],
  [1, '#ABEBFF', 0],
])}
${rad('glint', [
  [0, '#FFFFFF'],
  [1, '#F0FFFF', 0],
])}
<clipPath id="sphere"><circle cx="80" cy="80" r="72"/></clipPath>
<filter id="glow" x="-30%" y="-90%" width="160%" height="300%"><feGaussianBlur stdDeviation="15"/></filter>
<filter id="soft" x="-45%" y="-60%" width="190%" height="250%"><feGaussianBlur stdDeviation="6"/></filter>
<filter id="haze" x="-60%" y="-80%" width="220%" height="260%"><feGaussianBlur stdDeviation="3"/></filter>
</defs>`;
export const svg = (w, h, c, title) =>
  `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" font-family="Inter,Segoe UI,Arial,sans-serif" role="group" aria-label="${esc(title)}" style="display:block;width:100%;height:auto">${defs}${c}</svg>`;
export const logo = () =>
  p('M33 10A16 16 0 1 0 33 28', teal, 5.7) +
  p('M26.5 14A8.5 8.5 0 1 0 26.5 24', '#12B7A5', 4.5) +
  circ(34, 19, 3.6, '#193344') +
  t(47, 27, 'ConnectCare', 23, navy, 700, 'start', -0.95);
const icons = {
  ai: 'M3 10v4m4.5-8v12M12 2v20m4.5-15v10M21 10v4',
  user: 'M16 8a4 4 0 1 1-8 0 4 4 0 1 1 8 0M4 21v-1a6 6 0 0 1 6-5h4a6 6 0 0 1 6 5v1',
  wifi: 'M2 8c5-5 15-5 20 0M5 12q7-6 14 0m-11 4q4-4 8 0M12 20v-.1',
  bell: 'M10 20q2 3 4 0m-9-9q0-7 7-7t7 7v2q0 2 2 4H3q2-2 2-4zm7-7V2',
  pin: 'M20 10c0 5.5-8 12-8 12S4 15.5 4 10a8 8 0 0116 0M14.8 10a2.8 2.8 0 11-5.6 0 2.8 2.8 0 015.6 0',
  map: 'M3 6l6-3 6 3 6-3v15l-6 3-6-3-6 3zM9 3v15m6-12v15',
  stack: 'M2 7l10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5',
  calendar:
    'M5 5h14a2 2 0 012 2v12a2 2 0 01-2 2H5a2 2 0 01-2-2V7a2 2 0 012-2ZM3 10h18M8 3v4m8-4v4M9 15l2 2 4-4',
  file: 'M6 2h8l5 5v13a2 2 0 01-2 2H6a2 2 0 01-2-2V4a2 2 0 012-2zM13 2v6h6M8 12h7m-7 4h5',
  check: 'M4 12l5 5L20 6',
  tick: 'M21 12a9 9 0 1 1-5-8M9 11.5l3 3L21 5',
  edit: 'M4 16L17 3a3 3 0 014 4L8 20l-5 1zM14 6l4 4',
  clock: 'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M12 6v6l4 2',
  send: 'M3.5 10.5l17-7.5-6.8 18-3.1-7.9zM10.6 13.1L20 3.5',
  down: 'M6 9l6 6 6-6',
  right: 'M9 6l6 6-6 6',
  home: 'M3 10l9-7 9 7v10a1 1 0 01-1 1h-5v-7H9v7H4a1 1 0 01-1-1z',
  mail: 'M4 5h16a2 2 0 012 2v10a2 2 0 01-2 2H4a2 2 0 01-2-2V7a2 2 0 012-2M3 7l9 6 9-6',
  phone: 'M6 3h3l2 5-3 2q2 4 6 6l2-3 5 2v3a3 3 0 0 1-3 3C11 20 4 13 3 6a3 3 0 0 1 3-3',
  msg: 'M21 12a9 9 0 11-17 4l-1 5 5-1a9 9 0 1 0 13-8M8 12h.1m4 0h.1m4 0h.1',
  shield: 'M12 2l8 3v7c0 4-4 8-8 10-4-2-8-6-8-10V5zM8.5 12l2.25 2.25L15.5 9',
  globe: 'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M2 12h20M12 2q-9 10 0 20 9-10 0-20',
  plus: 'M12 4v16M4 12h16',
  close: 'M6 6l12 12M18 6L6 18',
  refresh: 'M20 10a8 8 0 10-1 7M20 4v6h-6',
  history: 'M3 10a9 9 0 1 1 1 7M3 5v5h5M12 7v5l4 2',
};
export const ic = (name, x = 0, y = 0, s = 22, c = teal, w = 1.8) =>
  g(x, y, p(icons[name], c, w), s / 24);
export function orb() {
  const f = (v) => +v.toFixed(2);
  const band = (curve1, curve2, fill, n = 25, o = 0.7) => {
    const a = curve1,
      b = curve2;
    let v = shape(
      'M' +
        a.slice(0, 2) +
        'C' +
        a.slice(2) +
        ' L' +
        b.slice(6) +
        ' C' +
        [...b.slice(4, 6), ...b.slice(2, 4), ...b.slice(0, 2)] +
        'Z',
      'url(#' + fill + ')',
      o,
    );
    return (
      v +
      repeat(n, (_, j) =>
        p(
          'M' +
            a.slice(0, 2).map((x, k) => f(x + (b[k] - x) * j)) +
            'C' +
            a.slice(2).map((x, k) => f(x + (b[k + 2] - x) * j)),
          white,
          0.61,
          'opacity="' + (0.06 + 0.49 * Math.pow(2 * j - 1, 2)) + '"',
        ),
      )
    );
  };
  return (
    circ(80, 80, 106, 'url(#aura)', 'none', 1, 0.46) +
    '<g clip-path="url(#sphere)">' +
    circ(80, 80, 72, 'url(#bulb)') +
    band([-5, 38, 69, -5, 70, 173, 165, 93], [-4, 75, 84, 44, 64, 165, 161, 111], 'b1', 34, 0.96) +
    band([-5, 38, 25, 190, 113, 130, 161, 14], [-8, 68, 24, 156, 143, -33, 158, 59], 'b3', 41, 0.92) +
    band([-5, 81, 24, -40, 133, 50, 157, 97], [-8, 64, 39, -62, 104, 129, 170, 65], 'b2', 36, 0.91) +
    band([-5, 86, 71, 2, 87, 158, 166, 54], [-10, 102, 37, 192, 117, 12, 163, 74], 'b4', 44, 0.86) +
    band([-3, 71, 54, 147, 109, 106, 154, 29], [-12, 49, 32, 185, 141, 166, 171, 62], 'b2', 35, 0.63) +
    band([4, 82, 66, 164, 121, 103, 161, 48], [8, 90, 79, 134, 144, 39, 156, 95], 'b1', 30, 0.7) +
    circ(46, 32, 44, 'url(#glint)', 'none', 1, 0.68) +
    circ(104, 108, 29, 'url(#glint)', 'none', 1, 0.68) +
    p('M16 59C40 -6 116 1 141 54', white, 1.2, 'opacity=".7"') +
    circ(80, 80, 71.2, 'none', '#ECFFFD', 1, 0.8) +
    '</g>'
  );
}
export function backdrop(w, h, hero = false) {
  let s = r(0, 0, w, h, 'url(#back)', 0);
  s += `<ellipse cx="${w * 0.28}" cy="${hero ? 220 : 80}" rx="${w * 0.46}" ry="390" fill="url(#mist)" opacity=".54"/><ellipse cx="${w * 0.8}" cy="180" rx="${w * 0.42}" ry="450" fill="url(#sky)" opacity=".56"/>`;
  if (hero)
    s += g(
      0,
      w < 600 ? 134 : 82,
      repeat(37, (_, k) =>
        p(
          'M-30 ' +
            (92 + 149 * k) +
            'C160 ' +
            (95 - 105 * k) +
            ' 343 ' +
            (314 - 144 * k) +
            ' 643 ' +
            (139 + 7 * k) +
            ' S1058 ' +
            (365 - 363 * k) +
            ' 1490 ' +
            (66 + 138 * k),
          'url(#wave)',
          0.92,
          'opacity=".56"',
        ),
      ),
      w / 1440,
    );
  return s;
}
export function router() {
  const antenna = (x, y, tilt) =>
    g(
      x,
      y,
      '<g transform="rotate(' +
        tilt +
        ')">' +
        r(-5, -109, 10, 111, 'url(#metal)', 5) +
        r(-7, -16, 14, 24, 'url(#side)', 3) +
        '</g>',
    );
  let s =
    '<ellipse cx="143" cy="205" rx="104" ry="16" fill="#082D3B" opacity=".45" filter="url(#soft)"/>';
  s += antenna(37, 146, -12) + antenna(97, 117, -7) + antenna(190, 126, 4) + antenna(248, 143, 11);
  s += shape(
    'M25 156L102 123Q110 119 125 123L254 145V167Q254 174 245 178L170 211Q159 215 148 213L32 188Q24 186 24 177Z',
    'url(#side)',
  );
  s += shape(
    'M26 151L101 116Q111 112 127 116L248 138Q267 144 250 153L172 189Q161 193 146 190L32 164Q15 160 26 151Z',
    'url(#pearl)',
  );
  s +=
    p('M28 162L150 190Q161 193 174 188L251 152', white, 1.3) +
    p('M26 178L145 204Q161 209 175 202L250 168', '#678B9B', 1.3, 'opacity=".52"');
  s += repeat(25, (i) =>
    p('M' + (182 + i * 2.7) + ' ' + (189 - i * 1.23) + 'v7', '#567883', 1.15, 'opacity=".65"'),
  );
  s += repeat(
    6,
    (i) =>
      circ(52 + i * 9, 176 + i * 2, 2.2, '#0B6F6C') +
      circ(52 + i * 9, 176 + i * 2, 1.55, i < 4 ? '#6CFBDF' : '#9AB8BC'),
  );
  return (
    s + '<g transform="matrix(1 .24 -.82 .42 130 139)">' + ic('wifi', 0, 0, 35, '#6C9099', 2.7) + '</g>'
  );
}
export function streetMap(id, w, h, area) {
  let seed = 17;
  const rnd = () => {
    seed = (seed * 16807) % 2147483647;
    return seed / 2147483647;
  };
  let c = r(-100, -100, 830, 480, '#E6ECEF', 0);
  const districts = [
    [-55, 57, 23],
    [155, 64, 23],
    [350, 179, -17],
    [95, 180, -19],
    [471, 0, -20],
    [285, -25, 10],
  ];
  for (const [x, y, rotation] of districts) {
    let s = '';
    for (let k = -4; k < 4; k++)
      for (let j = -3; j < 3; j++)
        s += r(k * 33, j * 29, 30, 26, rnd() > 0.9 ? '#C6E9D6' : '#F6F8F7', 3, '#E9EEEE', 0.7);
    c += g(x, y, '<g transform="rotate(' + rotation + ')">' + s + '</g>');
  }
  for (const d of [
    'M-10 58L83 81L168 99L291 143L520 60',
    'M121 -10L84 82L12 200',
    'M225 -20L171 99L134 199',
    'M355 -20L291 143L280 211',
    'M-30 120L61 138L187 168L356 79L508 25',
    'M166 3L319 37L524 111',
    'M435 -20L365 199',
  ])
    c += p(d, '#CFDCDC', 10) + p(d, white, 7);
  c += p('M408 -20Q370 111 516 188', '#ADDDEB', 12);

  return (
    '<defs><clipPath id="' +
    id +
    '"><rect width="' +
    w +
    '" height="' +
    h +
    '" rx="14"/></clipPath></defs><g clip-path="url(#' +
    id +
    ')"><g transform="scale(' +
    w / 470 +
    ' ' +
    h / 165 +
    ')">' +
    c +
    '</g>' +
    t(w * 0.15, h * 0.33, 'LAHORE', 12, '#667E89', 700, 'middle', 1.4) +
    t(w * 0.8, h * 0.68, area, 14, '#54707E', 700, 'middle') +
    circ(w / 2, h / 2 + 10, 42, '#04B19A', '#059D8F', 2, 0.13) +
    circ(w / 2, h / 2 + 10, 19, '#08BEA0', 'none', 0, 0.17) +
    circ(w / 2, h / 2 + 10, 5, teal, white, 2) +
    g(
      w / 2 - 23,
      h / 2 - 34,
      shape('M23 44C13 34 5 24 5 19a18 18 0 1136 0C41 24 33 34 23 44Z', teal) + circ(23, 18, 7, white),
    ) +
    r(w - 91, h - 25, 85, 20, white, 6, 'none', 0, 0.95) +
    t(w - 48, h - 11, 'Demo map', 12, slate, 400, 'middle') +
    '</g>'
  );
}
