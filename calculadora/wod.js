/* Estimador de WOD. Traducción de garmin_recovery/wod_estimate.py (V9.66): mismo método y mismos números que en el chat.
   Si cambia uno, hay que cambiar el otro. Sin acceso a la página: solo funciones. */
(function (root) {
  'use strict';

  // ---------------------------------------------------------------- utilidades iguales a las de Python
  const plain = t =>
    String(t || '')
      .normalize('NFKD')
      .replace(/[^\x00-\x7F]/g, '')
      .toLowerCase()
      .replace(/\s+/g, ' ')
      .trim();
  const words = t => plain(String(t || '').replace(/_/g, ' ')).replace(/-/g, ' ');
  const num = v => (typeof v === 'number' && Number.isFinite(v) && v > 0 ? v : null);
  const pyRound = x => {
    const f = Math.floor(x),
      d = x - f;
    return d < 0.5 ? f : d > 0.5 ? f + 1 : f % 2 === 0 ? f : f + 1;
  };
  const g = x => String(Number(Number(x).toPrecision(6)));
  const sum = a => a.reduce((s, x) => s + x, 0);
  const isDict = x => x !== null && typeof x === 'object' && !Array.isArray(x);
  const isNumber = x => typeof x === 'number' || typeof x === 'boolean';

  // (clave, nombre, patrón, segundos por repetición, kg de referencia). El orden manda.
  const DB = '(\\bdb\\b|dumbbell|mancuerna|\\bkb\\b|kettlebell)',
    rx = s => new RegExp(s);
  const MOVES = [
    ['burpee_pull', 'burpee pull-up', rx('burpee.*(pull|dominada|muscle)'), 6.5, null],
    ['burpee_box', 'burpee box jump', rx('burpee.*(box|cajon)'), 6.0, null],
    ['burpee', 'burpee', rx('burpee'), 4.5, null],
    ['high_pull', 'sumo deadlift high pull', rx('high pull|sdhp'), 2.0, 24],
    ['swing', 'swing', rx('swing'), 2.1, 24],
    ['wall_walk', 'wall walk', rx('wall ?walk'), 10.0, null],
    ['hspu', 'handstand push-up', rx('hspu|handstand push|flexion.*pino'), 2.5, null],
    ['devil_press', 'devil press', rx('devil'), 5.0, 22.5],
    ['man_maker', 'man maker', rx('man ?maker'), 9.0, 22.5],
    [
      'db_clean_oh',
      'clean y hombro con mancuerna',
      rx(`${DB}.*clean.*(s2oh|shoulder|jerk|overhead)|clean.*(jerk|s2oh).*${DB}`),
      3.0,
      22.5,
    ],
    ['db_clean', 'hang clean con mancuerna', rx(`${DB}.*clean|clean.*${DB}`), 1.8, 22.5],
    ['db_snatch', 'snatch con mancuerna', rx(`${DB}.*snatch|snatch.*${DB}`), 2.3, 22.5],
    ['db_thruster', 'thruster con mancuerna', rx(`(${DB}|single arm|alterno).*thruster|thruster.*${DB}`), 2.8, 22.5],
    [
      'db_push_press',
      'push press con mancuerna',
      rx(`${DB}.*(press|jerk|s2oh|overhead(?!\\s*squat))|(press|jerk|s2oh).*${DB}`),
      1.8,
      22.5,
    ],
    [
      'db_deadlift',
      'peso muerto con mancuernas',
      rx(`${DB}.*(deadlift|peso muerto)|(deadlift|peso muerto).*${DB}`),
      2.0,
      45,
    ],
    ['step_up', 'step up', rx('step ?(up|over)'), 3.1, null],
    ['cluster', 'cluster', rx('cluster'), 6.0, 50],
    ['squat_snatch', 'squat snatch', rx('squat snatch'), 6.0, 50],
    ['snatch', 'power snatch', rx('snatch|arrancada'), 2.6, 35],
    ['thruster', 'thruster', rx('thruster'), 2.5, 40],
    ['clean_jerk', 'clean & jerk', rx('(clean|cargada).*(jerk|envion|s2oh|overhead)'), 5.0, 60],
    ['squat_clean', 'squat clean', rx('squat clean'), 4.5, 60],
    ['clean', 'power clean', rx('clean|cargada'), 2.6, 47],
    ['deadlift', 'peso muerto', rx('deadlift|peso muerto'), 2.3, 80],
    ['bench', 'press de banca', rx('bench|banca'), 2.2, 60],
    ['push_press', 'push press o jerk', rx('push press|jerk|shoulder to overhead|s2oh|envion'), 2.0, 50],
    ['press', 'press de hombro', rx('(strict|shoulder|military) press|press (militar|estricto)'), 2.0, 40],
    ['muscle_up', 'muscle-up', rx('muscle ?up|\\bbmu\\b|\\brmu\\b'), 4.0, null],
    ['c2b', 'chest to bar', rx('chest ?to ?bar|c2b|\\bctb\\b'), 2.2, null],
    ['rope_climb', 'subida a la cuerda', rx('rope ?climb|trepa|subida.*cuerda'), 12.0, null],
    ['pull_up', 'dominada', rx('pull ?up|dominada|butterfly'), 1.55, null],
    ['t2b', 'toes to bar', rx('toes ?to ?(bar|ring)|t2b|ttb|knees? ?to ?elbow'), 2.2, null],
    ['box_jump', 'box jump', rx('box ?jump|cajon'), 2.8, null],
    ['wall_ball', 'wall ball', rx('wall ?ball'), 2.4, 9],
    ['lunge', 'zancada', rx('lunge|zancada'), 1.8, 22.5],
    ['pistol', 'pistol', rx('pistol'), 2.6, null],
    [
      'bar_squat',
      'sentadilla con barra',
      rx(`^(?!.*${DB}).*?((front|back|overhead) ?squat|\\bohs\\b|sentadilla (frontal|trasera|con barra))`),
      3.0,
      60,
    ],
    ['air_squat', 'sentadilla sin peso', rx('air ?squat|sentadillas? (al aire|libres?|sin peso)'), 1.3, null],
    ['squat', 'sentadilla goblet', rx('squat|sentadilla'), 2.2, 22.5],
    ['ghd', 'GHD sit-up', rx('\\bghd\\b'), 3.0, null],
    ['sit_up', 'abdominales', rx('sit ?up|abdominal|v ?(sit|up)|tuck ?up'), 2.05, null],
    ['dip', 'fondos', rx('\\bdips?\\b|fondos'), 2.0, null],
    ['ring_row', 'remo en anillas', rx('ring row|remo.*anilla'), 1.8, null],
    ['push_up', 'flexiones', rx('push ?up|flexion'), 1.4, null],
    ['double_under', 'double under', rx('double ?under|\\bdu\\b'), 0.6, null],
    ['single_under', 'comba simple', rx('single ?under|comba'), 0.45, null],
  ];
  // (clave, nombre, patrón, segundos por metro, segundos por caloría)
  const CARDIO = [
    ['run', 'carrera', rx('carrera|\\brun|correr'), 0.29, null],
    ['row', 'remo', rx('\\bremo|\\brow'), 0.24, 3.2],
    ['ski', 'SkiErg', rx('ski'), 0.26, 3.4],
    ['bike', 'bici', rx('bike|bici|assault|echo'), 0.1, 2.6],
    ['farmer', 'farmer carry', rx('farmer|carry'), 0.55, null],
    ['hs_walk', 'caminar en pino', rx('handstand walk|pino'), 1.2, null],
    ['lunge', 'zancada', rx('lunge|zancada'), 1.5, null],
    ['machine', 'calorías', rx('calor|maquina|\\bcal\\b'), null, 3.0],
  ];
  const NAMES = {};
  CARDIO.forEach(c => {
    NAMES[c[0]] = c[1];
  });
  MOVES.forEach(m => {
    NAMES[m[0]] = m[1];
  });
  const BARBELL = new Set([
    'squat_snatch',
    'snatch',
    'thruster',
    'cluster',
    'clean_jerk',
    'squat_clean',
    'clean',
    'deadlift',
    'push_press',
    'press',
    'bench',
    'bar_squat',
  ]);
  const LOAD_CLAMP = [0.6, 2.2],
    PRIOR_K = 1.4,
    SD_K = 0.4,
    SD_MOVE = 0.35,
    NOISE = 0.1,
    MIN_WODS = 8;
  const RANGE_Q = 0.8,
    RANGE_MIN = 0.12,
    RANGE_DEFAULT = 0.3,
    SIMILAR_MIN = 0.3,
    CLEAN_FROM = '2026-12-23',
    UNFINISHED = 'sin terminar, ',
    SHARED = 'a repartir',
    PAIR_START = 0.6;
  const INTERVALS = /emom|\be\d+ ?mo|cada \d|descanso|\d ?x ?amrap|amrap ?x ?\d|\bx ?\d+\b|acumulado|tabata/;

  // ---------------------------------------------------------------- leer un WOD
  const loadFactor = (key, load, ref) =>
    load && ref
      ? Math.min(LOAD_CLAMP[1], Math.max(LOAD_CLAMP[0], (load / ref) ** (BARBELL.has(key) ? 0.9 : 0.5)))
      : 1.0;

  function movement(name) {
    const p = words(name),
      m = MOVES.find(x => x[2].test(p));
    return m ? [m[0], m[3], m[4]] : null;
  }

  /** Una línea del WOD en segundos de partida. La página puede dar ya la clave (key) o los segundos (sec) de un movimiento que no está en la lista. */
  function line(item, reps) {
    const dist = num(item.distance_m),
      cal = num(item.calories);
    if (dist || cal) {
      const c = CARDIO.find(x => (item.key ? x[0] === item.key : x[2].test(words(item.name))) && x[dist ? 3 : 4]);
      return c ? { key: c[0], qty: dist || cal, unit: dist ? 'm' : 'cal', sec: (dist || cal) * c[dist ? 3 : 4] } : null;
    }
    const n = num(reps !== undefined && reps !== null ? reps : item.reps);
    const own = item.key ? MOVES.find(x => x[0] === item.key) : null;
    const m = num(item.sec)
      ? ['otro:' + words(item.name), item.sec, null]
      : own
        ? [own[0], own[3], own[4]]
        : movement(item.name);
    if (!n || !m) return null;
    return { key: m[0], qty: n, unit: 'reps', sec: n * m[1] * loadFactor(m[0], num(item.load_kg), m[2]) };
  }

  function linesOf(d) {
    const k = ['performed_round', 'prescribed_round', 'exercises', 'prescribed'].find(
      x => Array.isArray(d[x]) && d[x].length,
    );
    return (k ? d[k] : []).filter(x => isDict(x) && x.name);
  }

  function work(items) {
    if (!items.length || items.some(x => !x)) return null;
    const out = {};
    for (const x of items) out[x.key] = (out[x.key] || 0) + x.sec;
    return out;
  }

  /** Lo que pide el WOD. Cada línea lleva además de qué serie (set) y de qué fila (row) sale, para dibujar el reloj. */
  function plan(d) {
    const fmt = plain(d.format),
      L = linesOf(d),
      amrap = fmt.includes('amrap');
    let m = /amrap ?(\d+)/.exec(fmt);
    const limit =
      (amrap
        ? (num(d.duration_minutes) || (m ? Number(m[1]) : 0)) * 60
        : num(d.time_cap_seconds) || (num(d.time_cap_minutes) || 0) * 60) || null;
    m = /(\d+) ?(?:x\b|rft|rounds?|rondas?)/.exec(fmt);
    const n = amrap ? 1 : Math.trunc(num(d.rounds) || (m ? Number(m[1]) : 1));
    m = /\d+(?:-\d+){1,}/.exec(fmt);
    const common = Array.isArray(d.prescribed_rounds) ? d.prescribed_rounds : m ? m[0].split('-').map(Number) : [];
    const own = x => Array.isArray(x.reps_scheme);
    const free = L.filter(x => !['reps', 'distance_m', 'calories'].some(k => num(x[k])) && !own(x));
    const sets = Math.max(0, ...L.filter(own).map(x => x.reps_scheme.length), free.length ? common.length : 0);
    const items = [],
      unknown = [];
    for (let i = 0; i < (sets || 1); i++) {
      L.forEach((x, row) => {
        const s = own(x) ? x.reps_scheme : free.includes(x) ? common : null;
        if (s !== null && i >= s.length) return;
        const got = line(x, s !== null ? s[i] : null);
        if (got) items.push({ ...got, name: String(x.name), set: x.set ?? i, row: x.row ?? row });
        else if (!unknown.includes(String(x.name))) unknown.push(String(x.name));
      });
    }
    return { kind: amrap ? 'amrap' : 'time', round: items, n: sets ? 1 : Math.max(1, n), limit, unknown, sets };
  }

  function partial(perf) {
    let p = perf.partial_round || perf.partial || [];
    p = Array.isArray(p) ? p.filter(isDict) : [];
    if (!p.length && num(perf.extra_distance_m)) p = [{ name: perf.extra_exercise, distance_m: perf.extra_distance_m }];
    return p;
  }

  const extra = perf =>
    isDict(perf.extra_reps) ? sum(Object.values(perf.extra_reps).filter(v => num(v))) : num(perf.extra_reps) || 0;

  function done(detail, perf) {
    const L = linesOf(detail);
    const lineOf = total => {
      const key = (movement(total) || [''])[0],
        w = words(total).split(' ').filter(Boolean);
      const same = L.filter(x => (movement(x.name) || [''])[0] === key);
      const near = L.filter(x => {
        const have = new Set(words(x.name).split(' '));
        return w.every(q => have.has(q));
      });
      return (same.length ? same : near)[0] || null;
    };
    let items = [];
    for (const [k, v] of Object.entries(isDict(perf.totals) ? perf.totals : {})) {
      const n = num(v);
      if (!n || k.endsWith('_kg') || k.startsWith('calories')) continue;
      if (k.endsWith('_reps')) {
        const x = lineOf(k.slice(0, -5)) || { name: k.slice(0, -5) };
        items.push(line({ name: x.name, reps: n, load_kg: x.load_kg }));
      } else if (k.endsWith('_m')) items.push(line({ name: k.slice(0, -2), distance_m: n }));
      else if (k.endsWith('_cal')) items.push(line({ name: k.slice(0, -4), calories: n }));
    }
    if (items.length) return work(items);
    const rounds = num(perf.rounds_complete);
    if (rounds && L.length) {
      items = L.map(x => {
        if (!(x.distance_m || x.calories)) return line(x, (num(x.reps) || 0) * rounds || null);
        const y = { ...x };
        for (const k of ['distance_m', 'calories']) if (num(x[k])) y[k] = x[k] * rounds;
        return line(y);
      });
      const part = partial(perf),
        by = {};
      let left = extra(perf);
      for (const x of L) by[plain(x.name)] = x.load_kg;
      for (const x of part) items.push(line({ load_kg: by[plain(x.name || '')], ...x }));
      if (left && !part.length)
        for (const x of L) {
          const q = Math.min(left, num(x.reps) || 0);
          if (q) {
            items.push(line(x, q));
            left -= q;
          }
        }
      return work(items);
    }
    if (perf.completed === true) {
      const p = plan(detail);
      return p.unknown.length ? null : work([].concat(...Array.from({ length: p.n }, () => p.round)));
    }
    return null;
  }

  function mmss(sec) {
    const s = pyRound(sec);
    return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
  }

  function progressText(rounds, part) {
    const out = [`${g(rounds)} ${rounds === 1 ? 'ronda' : 'rondas'}`];
    for (const unit of ['m', 'cal', 'reps']) {
      const q = sum(part.filter(p => p[0] === unit).map(p => p[1]));
      if (q) out.push(`${g(q)} ${unit === 'reps' && q === 1 ? 'rep' : unit}`);
    }
    return out.join(' + ');
  }

  function resultText(perf, kind, sec) {
    if (kind === 'time') return mmss(sec);
    const k = ['rounds_complete', 'rounds_completed'].find(x => isNumber(perf[x]));
    let txt;
    if (k !== undefined) {
      const part = partial(perf).map(x =>
        num(x.distance_m) ? ['m', x.distance_m] : num(x.calories) ? ['cal', x.calories] : ['reps', num(x.reps) || 0],
      );
      if (!part.some(([u, v]) => u === 'reps' && v)) part.push(['reps', extra(perf)]);
      txt = progressText(Number(perf[k]), part);
    } else {
      const n = num(perf.reps_done) || num(perf.total_reps);
      txt = n ? `${g(n)} reps` : 'sin detalle';
    }
    return kind === 'amrap' ? txt : UNFINISHED + txt;
  }

  /** Por parejas y todo a repartir: trabaja uno mientras el otro descansa. */
  function shared(d) {
    const L = linesOf(d);
    return plain(d.team).includes('pareja') && L.length > 0 && L.every(x => plain(x.split || d.split) === SHARED);
  }

  function excluded(d, title, pairs) {
    const t = plain(title),
      fmt = plain(d.format),
      several = d.team || d.partner_workout || (t + fmt).includes('pareja') || (t + fmt).includes('equipo');
    if (pairs ? !shared(d) : several) return 'es por equipos, o por parejas sin ser todo a repartir';
    if (
      INTERVALS.test(fmt) ||
      ['interval_seconds', 'rest_seconds', 'work_seconds', 'intervals_per_round'].some(k => d[k])
    )
      return 'lleva intervalos o descansos marcados';
    return null;
  }

  function parse(detail, title, pairs) {
    const d = isDict(detail) ? detail : {},
      perf = isDict(d.performed) ? { ...d.performed } : {};
    if (d.type !== 'metcon' || excluded(d, title || '', pairs)) return null;
    if (pairs) delete perf.totals; // los totales son solo su parte; las rondas, de los dos
    const finish = num(d.finish_time_seconds) || num(perf.finish_time_seconds),
      p = plan(d);
    let kind, sec;
    if (finish) [kind, sec] = ['time', finish];
    else if (p.kind === 'amrap' && p.limit) {
      if (!(partial(perf).length || extra(perf) || perf.extra_reps === 0)) return null;
      [kind, sec] = ['amrap', p.limit];
    } else if (p.limit && perf.completed === false) [kind, sec] = ['cap', p.limit];
    else return null;
    const w = done(d, perf);
    if (!w) return null;
    return { seconds: sec, work: w, kind, result: resultText(perf, kind, sec), detail: d };
  }

  /** Los WOD de la hoja que sirven de referencia, de más antiguo a más reciente. rows: [{Fecha, 'ID actividad', Actividad, Notas, 'Detalle JSON'}]
      Con pairs, los que hizo por parejas a repartir, en lugar de los individuales. */
  function loadHistory(rows, unknown, pairs) {
    const out = [];
    rows.forEach((r, i) => {
      let p = null,
        d;
      try {
        d = isDict(r['Detalle JSON']) ? r['Detalle JSON'] : JSON.parse(r['Detalle JSON'] || '{}');
        p = parse(d, r.Actividad || '', pairs);
        if (!p && unknown && d.type === 'metcon' && !excluded(d, r.Actividad || '', pairs))
          plan(d).unknown.forEach(x => {
            if (!unknown.includes(x)) unknown.push(x);
          });
      } catch (e) {
        return;
      }
      if (p)
        out.push({
          ...p,
          date: String(r.Fecha || '').slice(0, 10),
          title: String(r.Actividad || ''),
          order: i,
          activity_id: String(r['ID actividad'] || ''),
          rpe: num(p.detail.rpe),
        });
    });
    return out.sort((a, b) => (a.date < b.date ? -1 : a.date > b.date ? 1 : a.order - b.order));
  }

  // ---------------------------------------------------------------- aprender de los WOD anteriores
  function solve(a, b) {
    const n = b.length,
      m = a.map((row, i) => [...row, b[i]]);
    for (let c = 0; c < n; c++) {
      let p = c;
      for (let r = c + 1; r < n; r++) if (Math.abs(m[r][c]) > Math.abs(m[p][c])) p = r;
      [m[c], m[p]] = [m[p], m[c]];
      for (let r = c + 1; r < n; r++) {
        const f = m[r][c] / m[c][c];
        if (f) for (let k = c; k <= n; k++) m[r][k] -= f * m[c][k];
      }
    }
    const x = new Array(n).fill(0);
    for (let r = n - 1; r >= 0; r--) {
      let s = 0;
      for (let k = r + 1; k < n; k++) s += m[r][k] * x[k];
      x[r] = (m[r][n] - s) / m[r][r];
    }
    return x;
  }

  function fit(history) {
    const keys = [...new Set(history.flatMap(w => Object.keys(w.work)))].sort(),
      n = keys.length + 1;
    const pen = [1 / SD_K ** 2, ...keys.map(() => 1 / SD_MOVE ** 2)];
    const a = Array.from({ length: n }, (_, i) => Array.from({ length: n }, (_, j) => (i === j ? pen[i] : 0)));
    const b = [PRIOR_K * pen[0], ...keys.map(() => 0)];
    for (const w of history) {
      const x = [sum(Object.values(w.work)) / w.seconds, ...keys.map(k => (w.work[k] || 0) / w.seconds)];
      for (let i = 0; i < n; i++)
        if (x[i]) {
          b[i] += x[i] / NOISE ** 2;
          for (let j = 0; j < n; j++) a[i][j] += (x[i] * x[j]) / NOISE ** 2;
        }
    }
    const s = solve(a, b),
      moves = {},
      seen = {};
    keys.forEach((k, i) => {
      moves[k] = s[i + 1];
      seen[k] = history.filter(w => k in w.work).length;
    });
    return { k: s[0], moves, n: history.length, seen };
  }

  const pace = (model, key) => Math.max(0.3, model.k + (model.moves[key] || 0));
  const secondsFor = (w, model) => sum(Object.entries(w).map(([k, v]) => v * pace(model, k)));

  function spread(errors) {
    if (errors.length < 5) return RANGE_DEFAULT;
    const e = errors.map(Math.abs).sort((x, y) => x - y);
    return Math.max(RANGE_MIN, e[Math.min(e.length - 1, Math.ceil(RANGE_Q * e.length) - 1)]);
  }

  function overlap(a, b) {
    const ta = sum(Object.values(a)),
      tb = sum(Object.values(b));
    return ta && tb ? sum(Object.entries(a).map(([k, v]) => Math.min(v / ta, (b[k] || 0) / tb))) : 0;
  }

  function similarSeconds(w, history) {
    const ws = history.map(h => [overlap(w, h.work) + 0.15, h.seconds / sum(Object.values(h.work))]);
    return (sum(Object.values(w)) * sum(ws.map(([p, r]) => p * r))) / sum(ws.map(([p]) => p));
  }

  // ---------------------------------------------------------------- estimar
  /** El mismo WOD, con k veces el tiempo. */
  const times = (p, k) => ({ ...p, round: p.round.map(x => ({ ...x, sec: x.sec * k })) });

  /** Resultado de un WOD al ritmo aprendido, por piezas. */
  function reach(p, model) {
    const sec = p.round.map(x => x.sec * pace(model, x.key)),
      one = sum(sec),
      limit = p.limit;
    if (p.kind === 'time' && (!limit || one * p.n <= limit)) return { finished: true, seconds: one * p.n, one };
    let t = limit % one;
    const rounds = Math.round((limit - t) / one),
      part = [];
    for (let i = 0; i < p.round.length; i++) {
      const x = p.round[i],
        q = x.qty * Math.min(1, t / sec[i]);
      part.push([x.unit, x.unit === 'm' ? 10 * Math.floor(q / 10 + 1e-9) : Math.floor(q + 1e-9)]);
      t -= sec[i];
      if (t <= 0) break;
    }
    return { finished: false, rounds, part, one, share: limit / one };
  }

  function at(p, model) {
    const r = reach(p, model);
    if (r.finished) return mmss(r.seconds);
    let txt;
    if (p.kind === 'amrap' || p.n > 1) txt = progressText(r.rounds, r.part);
    else if (p.round.every(x => x.unit === 'reps'))
      txt = `${g(sum(r.part.map(x => x[1])))} de ${g(sum(p.round.map(x => x.qty)))} reps`;
    else txt = `${pyRound(r.share * 100)} % del WOD`;
    return p.kind === 'amrap' ? txt : UNFINISHED + txt;
  }

  function range(p, model, half) {
    const one = sum(p.round.map(x => x.sec * pace(model, x.key))),
      limit = p.limit,
      fast = one * Math.exp(-half),
      slow = one * Math.exp(half);
    if (p.kind === 'amrap') {
      const [a, b] = [slow, fast].map(x => g(pyRound((limit / x) * 2) / 2).replace('.', ','));
      return `de ${a} a ${b} rondas`;
    }
    const fin = [fast, slow].map(x => (limit && x * p.n > limit ? null : mmss(10 * pyRound((x * p.n) / 10))));
    const pct = [fast, slow].map(x => (limit ? pyRound((limit / (x * p.n)) * 100) : null));
    if (fin[1]) return `de ${fin[0]} a ${fin[1]}`;
    return fin[0] ? `de ${fin[0]} a quedarte en el ${pct[1]} %` : `sin terminar, del ${pct[1]} al ${pct[0]} %`;
  }

  const ready = p => !(!p.round.length || p.unknown.length || (p.kind === 'amrap' && !p.limit));
  const forecast = (p, model, half) =>
    ready(p) ? { estimate: at(p, model), range: range(p, model, half) } : { estimate: null, range: null };

  /** Un WOD ya hecho frente a lo estimado. */
  function outcome(w, model, half, k = 1) {
    const est = secondsFor(w.work, model) * k,
      err = Math.log(w.seconds / est);
    return {
      ...w,
      expected: est,
      error: err,
      half,
      hit: Math.abs(err) <= half,
      faster_pct: pyRound((est / w.seconds - 1) * 100),
      ...forecast(times(plan(w.detail), k), model, half),
    };
  }

  function backtest(history) {
    const out = [];
    for (let i = MIN_WODS; i < history.length; i++) {
      const w = history[i],
        past = history.slice(0, i);
      out.push({
        ...outcome(w, fit(past), spread(out.map(x => x.error))),
        similar_error: Math.log(w.seconds / similarSeconds(w.work, past)),
      });
    }
    return out;
  }

  // ---------------------------------------------------------------- por parejas, a repartir
  /** Cuánto cambia el tiempo según el compañero (1,2: tarda un 20 % más que él), que hace la mitad. */
  const partner = d => 1 + ((num(d.partner_pace) || 1) - 1) / 2;

  /** Parte de lo que tardaría solo que tardan entre los dos: media de sus WOD por parejas y el valor de partida. */
  function pairFactor(pairs, model) {
    const logs = pairs.map(w => Math.log(w.seconds / secondsFor(w.work, model) / partner(w.detail)));
    return Math.exp((Math.log(PAIR_START) + sum(logs)) / (1 + logs.length));
  }

  /** Cada WOD por parejas estimado solo con lo anterior a ese día. */
  function pairBacktest(pairs, history, bt) {
    const out = [];
    pairs.forEach((w, i) => {
      const past = history.filter(h => h.date < w.date);
      if (past.length < MIN_WODS) return;
      const model = fit(past),
        half = Math.max(spread(bt.filter(x => x.date < w.date).map(x => x.error)), spread(out.map(x => x.error)));
      out.push(outcome(w, model, half, pairFactor(pairs.slice(0, i), model) * partner(w.detail)));
    });
    return out;
  }

  const mae = errors => (sum(errors.map(e => Math.abs(Math.exp(-e) - 1))) / errors.length) * 100;

  /** Lo aprendido hasta hoy: se calcula una vez por historial. */
  function learn(history, pairs = []) {
    const bt = backtest(history),
      model = fit(history);
    return { history, bt, model, half: spread(bt.map(x => x.error)), pairs, pbt: pairBacktest(pairs, history, bt) };
  }

  function scoreboard(history, bt) {
    bt = bt || backtest(history);
    if (!bt.length) return { wods: history.length, n: 0, rows: [] };
    const clean = bt.filter(x => x.date >= CLEAN_FROM);
    return {
      wods: history.length,
      n: bt.length,
      rows: [...bt].reverse(),
      mae_pct: pyRound(mae(bt.map(x => x.error))),
      similar_mae_pct: pyRound(mae(bt.map(x => x.similar_error))),
      inside: bt.filter(x => x.hit).length,
      clean_from: CLEAN_FROM,
      clean: {
        n: clean.length,
        mae_pct: clean.length ? pyRound(mae(clean.map(x => x.error))) : null,
        inside: clean.filter(x => x.hit).length,
      },
    };
  }

  function estimate(detail, history, known) {
    const pair = shared(detail);
    let why = excluded(detail, String(detail.title || ''), pair),
      p = plan(detail);
    if (!why && p.unknown.length) why = 'no reconozco (o les falta la cantidad): ' + p.unknown.join(', ');
    if (!why && (!p.round.length || (p.kind === 'amrap' && !p.limit)))
      why = 'falta la lista de movimientos o la duración';
    if (!why && history.length < MIN_WODS) why = `solo hay ${history.length} WOD anteriores con resultado claro`;
    if (why) return { ok: false, why, unknown: p.unknown };
    const { bt, model, pairs, pbt, ...k0 } = known || learn(history),
      seen = new Set(Object.keys(model.seen));
    let half = k0.half,
      duo = null;
    if (pair) {
      const k = pairFactor(pairs, model) * partner(detail);
      pairs.forEach(w => Object.keys(w.work).forEach(x => seen.add(x)));
      half = Math.max(half, spread(pbt.map(x => x.error)));
      p = times(p, k);
      duo = { factor: k, n: pairs.length, rows: [...pbt].reverse() };
    }
    const one = work(p.round);
    const sims = history
      .map(h => [overlap(one, h.work), h])
      .sort((a, b) => b[0] - a[0] || (a[1].date < b[1].date ? 1 : a[1].date > b[1].date ? -1 : 0));
    const lines = {};
    for (const x of p.round) lines[x.name] = (lines[x.name] || 0) + x.sec * pace(model, x.key);
    return {
      ok: true,
      kind: p.kind,
      rounds: p.n,
      limit: p.limit,
      pair: duo,
      plan: p,
      model,
      half,
      bt,
      seen,
      ...forecast(p, model, half),
      reach: reach(p, model),
      round_seconds: sum(Object.values(lines)),
      lines,
      similar_estimate: at(p, { k: similarSeconds(one, history) / sum(Object.values(one)), moves: {} }),
      no_history: [...new Set(p.round.filter(x => !seen.has(x.key)).map(x => NAMES[x.key] || x.name))].sort(),
      similar: sims
        .slice(0, 3)
        .filter(([s]) => s >= SIMILAR_MIN)
        .map(([s, h]) => ({ ...h, overlap: s })),
    };
  }

  root.WOD = {
    MOVES,
    CARDIO,
    NAMES,
    plain,
    words,
    num,
    pyRound,
    g,
    sum,
    isDict,
    movement,
    line,
    linesOf,
    plan,
    parse,
    loadHistory,
    solve,
    fit,
    pace,
    secondsFor,
    spread,
    overlap,
    reach,
    at,
    range,
    forecast,
    backtest,
    learn,
    scoreboard,
    estimate,
    mmss,
    shared,
    excluded,
    MIN_WODS,
    CLEAN_FROM,
  };
})(typeof window === 'undefined' ? globalThis : window);
