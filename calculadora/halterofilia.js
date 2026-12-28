/* Estimador de halterofilia. Traducción de garmin_recovery/lift_estimate.py (V9.67): mismo método y mismos números que en el chat.
   Al final, lo que solo hace esta página: calentamiento, mejores singles y porcentajes. */
(function (root) {
  'use strict';
  const { plain, num, pyRound, g, sum, isDict, solve } = root.WOD;

  const BASES = {
    'squat clean': 1.0,
    'power clean': 0.88,
    'squat snatch': 0.78,
    'power snatch': 0.68,
    'push press': 0.72,
    'split jerk': 1.0,
  };
  const HANG = '(\\bhang\\b|colgad|cadera|\\bhip\\b)',
    rx = s => new RegExp(s);
  // (movimiento, patrón, levantamiento del que parte, cuánto se carga frente a él). El orden manda.
  const LIFTS = [
    ['hang squat snatch', rx(`${HANG}.*squat snatch|squat snatch.*${HANG}`), 'squat snatch', 0.95],
    ['snatch pull', rx('snatch.*\\bpull|tiron.*arrancada'), 'squat snatch', 1.1],
    ['hang power snatch', rx(`${HANG}.*(snatch|arrancada)|(snatch|arrancada).*${HANG}`), 'power snatch', 0.95],
    ['power snatch', rx('power snatch|arrancada.*potencia'), 'power snatch', 1.0],
    ['squat snatch', rx('snatch|arrancada'), 'squat snatch', 1.0],
    ['hang squat clean', rx(`${HANG}.*squat clean|squat clean.*${HANG}`), 'squat clean', 0.95],
    ['clean pull', rx('clean.*\\bpull|tiron.*cargada'), 'squat clean', 1.1],
    ['hang power clean', rx(`${HANG}.*(clean|cargada)|(clean|cargada).*${HANG}`), 'power clean', 0.95],
    ['power clean', rx('power clean|cargada.*potencia'), 'power clean', 1.0],
    ['squat clean', rx('clean|cargada'), 'squat clean', 1.0],
    ['push press', rx('push press'), 'push press', 1.0],
    ['push jerk', rx('(push|power) jerk'), 'split jerk', 0.93],
    ['split jerk', rx('jerk|envion'), 'split jerk', 1.0],
    ['overhead squat', rx('overhead squat|\\bohs\\b'), 'squat snatch', 1.05],
    ['front squat', rx('front squat|sentadilla frontal'), 'squat clean', 1.15],
  ];
  const INFO = Object.fromEntries(LIFTS.map(([n, , base, f]) => [n, [base, f]]));
  const ONLY_IN_COMPLEX = new Set(['front squat', 'overhead squat']);
  const NOT_A_LIFT =
    /\bdb\b|dumbbell|mancuerna|\bkb\b|kettlebell|landmine|deadlift|peso muerto|\bgrip\b|agarre|\bdip\b|thruster|snatch (push )?press/;
  const WORDS = new Set(
    (
      'squat power hang hip snatch clean jerk push split press pull high front overhead ohs arrancada cargada envion tiron potencia ' +
      'sentadilla frontal colgado colgada cadera suelo floor barra barbell bb con de desde el la the from'
    ).split(' '),
  );
  const HOW = /\b(touch|drop) ?(&|and|y|n) ?go\b|\bt ?& ?g\b|\btng\b|\bunbroken\b/g;
  const SKIP = /calentamiento|aproximacion|warm ?up|\b\d?rm\b|\bmaxim[oa]\b/;

  const PRIORS = {
    level: [Math.log(100), 0.4],
    complex: [-0.12, 0.1],
    reps: [-0.04, 0.015],
    prep: [-0.05, 0.06],
    rpe: [0.035, 0.02],
    weeks: [0.004, 0.006],
  };
  const SD_BASE = 0.12,
    SD_VARIANT = 0.07,
    NOISE = 0.05,
    OTHER_VARIANT = [-0.08, 0.12],
    HALF_LIFE = 60,
    MAX_GAP = 14;
  const REF_RPE = 7.0,
    MIN_RPE = 5.5,
    MAX_RPE = 9.0,
    MIN_SESSIONS = 5,
    RANGE_Q = 0.8,
    RANGE_K = 1.28,
    RANGE_K_DEFAULT = 1.6,
    START_STEP = 0.05,
    BAR = 20;
  const CLEAN_FROM = '2026-12-23',
    DAY = 86400000;
  const ord = d => {
    const [y, m, q] = d.split('-').map(Number);
    return Date.UTC(y, m - 1, q) / DAY;
  };
  const median = a => {
    const s = [...a].sort((x, y) => x - y),
      n = s.length;
    return n % 2 ? s[(n - 1) / 2] : (s[n / 2 - 1] + s[n / 2]) / 2;
  };
  const mean = a => sum(a) / a.length;

  // ---------------------------------------------------------------- leer un bloque
  const find = p => (LIFTS.find(([, r]) => r.test(p)) || [null])[0];

  function movement(name) {
    let p = plain(name)
      .replace(/-/g, ' ')
      .replace(/\b(snatch|press)es\b|\b(clean|jerk|pull|squat)s\b/g, (_, a, b) => a || b);
    p = p
      .replace(/\b\d+ ?x ?\d+\b|\bemom\b/g, ' ')
      .split(' ')
      .filter(Boolean)
      .join(' ');
    const hit = NOT_A_LIFT.test(p) ? null : find(p);
    return hit && (p.match(/[a-z0-9]+/g) || []).some(w => !WORDS.has(w)) ? p : hit;
  }

  function parts(name) {
    let p = plain(String(name || '').replace(/\([^)]*\)/g, ' ')).replace(HOW, ' ');
    p = p.replace(/\b(complex|complejo)\b:?|(\s(?:&|and|y)\s|\/)/g, (_, a, b) => (b ? ' + ' : ' '));
    const m = /\b(\d) ?-? ?posi(?:tions?|cion(?:es)?)\b(.*)/.exec(p);
    if (m) {
      const lift = movement(m[2]);
      return lift ? [[Number(m[1]), `${m[1]}-position ${lift}`]] : [];
    }
    const out = p.split('+').map(piece => {
      const q = /^\s*(\d+)\s+(.+)/.exec(piece);
      return [q ? Number(q[1]) : 1, movement(q ? q[2] : piece)];
    });
    return out.every(([, n]) => n) ? out : [];
  }

  function info(name) {
    const n = name.split('-position ').pop();
    return INFO[n] || [INFO[find(n) || 'squat clean'][0], Math.exp(OTHER_VARIANT[0])];
  }

  function liftOf(pieces) {
    const names = pieces.map(([, n]) => n);
    if (!names.length || names.every(n => ONLY_IN_COMPLEX.has(n))) return null;
    let low = null;
    for (const n of names) {
      const i = info(n),
        v = BASES[i[0]] * i[1];
      if (!low || v < low[1]) low = [i[0], v];
    }
    if (pieces.length === 1) {
      const isComplex = names[0].includes('-position ');
      return { key: names[0], size: isComplex ? pieces[0][0] : 1, base: low[0], complex: isComplex };
    }
    return {
      key: pieces.map(([k, n]) => (k > 1 ? `${k} ${n}` : n)).join(' + '),
      size: sum(pieces.map(([k]) => k)),
      base: low[0],
      complex: true,
    };
  }

  function rounds(reps, lift) {
    const n = Math.trunc(num(reps) || 1);
    return lift.complex && n % lift.size === 0 ? Math.floor(n / lift.size) : n;
  }

  /** Nombre, movimientos, series, RPE y ejercicio de origen de cada bloque, en las formas que usa el Detalle JSON. */
  function raw(d) {
    const dicts = x => (Array.isArray(x) ? x.filter(isDict) : []);
    const rpe = e => num(e.top_set_rpe) || num(e.rpe) || num(d.rpe) || null;
    const out = [],
      complexes = dicts(d.complexes);
    for (const c of complexes)
      if (!c.approach) {
        const reps = isDict(c.reps) ? c.reps : {};
        const name =
          Object.entries(reps)
            .map(([m, n]) => `${n} ${m}`)
            .join(' + ') || c.name;
        out.push([c.name, parts(name), (c.loads_kg || []).map(w => ({ load_kg: w })), rpe(c), c]);
      }
    const items = [
      ...(d.exercise ? [d] : []),
      ...dicts(d.blocks).flatMap(b => dicts(b.exercises).map(e => ({ ...e, rpe: e.rpe || b.rpe }))),
      ...dicts(d.exercises),
    ];
    for (const e of items) {
      const sets = dicts(e.sets).filter(
        s => !s.approach && !(complexes.length && s.complex) && !s.failed && s.reps !== 0,
      );
      if (sets.length && (e.load_unit === undefined || e.load_unit === null || e.load_unit === 'kg_total_barra')) {
        const name = e.exercise || e.name;
        out.push([name, parts(name), sets, rpe(e), e]);
      }
    }
    return out;
  }

  const schemeText = reps => (new Set(reps).size === 1 ? `${reps.length}x${reps[0]}` : reps.join('-'));
  const family = b => (b.base.includes('snatch') ? 'snatch' : b.base === 'push press' ? 'press' : 'clean');
  const markPrep = out => out.map((b, i) => ({ ...b, prep: out.slice(i + 1).some(x => family(x) === family(b)) }));

  function round1(kg) {
    const t = kg * 10,
      f = Math.floor(t);
    return (Math.abs(t - f - 0.5) < 1e-9 ? (f % 2 ? f + 1 : f) : Math.round(t)) / 10;
  }
  const kgText = kg => g(round1(kg)).replace('.', ',');

  function blocks(detail, title, notes) {
    const d = isDict(detail) ? detail : {};
    if (!['strength', 'mixed_strength'].includes(d.type) || d.benchmark) return [];
    const found = [];
    for (const [name, pieces, rawSets, rpe, src] of raw(d)) {
      const lift = liftOf(pieces);
      let sets = !lift
        ? []
        : rawSets.flatMap(s =>
            Array.from({ length: Math.trunc(num(s.count) || 1) }, () => [rounds(s.reps, lift), num(s.load_kg)]),
          );
      sets = sets.filter(([, w]) => w);
      if (!sets.length || SKIP.test(plain(name))) continue;
      const n = sets.length - 1,
        r0 = sets[0][0],
        split = new Map();
      if (
        n > 1 &&
        r0 > 1 &&
        sets.slice(0, -2).every(([r]) => r === r0) &&
        sets[n - 1][0] + sets[n][0] === r0 &&
        new RegExp(`\\b${n} ?x ?${r0}\\b`).test(`${title || ''} ${notes || ''}`.toLowerCase().replace(/×/g, 'x'))
      ) {
        const two = sets.slice(-2),
          load = sum(two.map(([r, w]) => r * w)) / r0;
        split.set(load, two.map(([r, w]) => `${r}×${kgText(w)}`).join(' + '));
        sets = [...sets.slice(0, -2), [r0, load]];
      }
      const prev = found[found.length - 1];
      if (prev && prev.key === lift.key && prev.sets[prev.sets.length - 1][0] === sets[sets.length - 1][0]) {
        prev.sets.push(...sets);
        split.forEach((v, k) => prev.split.set(k, v));
      } else found.push({ ...lift, sets, rpe, split, src });
    }
    return markPrep(
      found.map(b => {
        const [reps, top] = b.sets.reduce((m, s) => (s[1] > m[1] || (s[1] === m[1] && s[0] > m[0]) ? s : m));
        const loads = b.sets.map(s => s[1]);
        return {
          key: b.key,
          size: b.size,
          base: b.base,
          complex: b.complex,
          rpe: b.rpe,
          top,
          reps,
          scheme: schemeText(b.sets.map(s => s[0])),
          loads: loads.slice(0, loads.indexOf(top) + 1),
          result: b.split.get(top) || kgText(top),
          first: loads[0],
          src: b.src,
        };
      }),
    );
  }

  const detailOf = r => (isDict(r['Detalle JSON']) ? r['Detalle JSON'] : JSON.parse(r['Detalle JSON'] || '{}'));
  const dayOf = r => {
    const s = String(r.Fecha || '').slice(0, 10);
    return /^\d{4}-\d{2}-\d{2}$/.test(s) && !Number.isNaN(Date.parse(s)) ? s : null;
  };

  function loadHistory(rows) {
    const out = [];
    rows.forEach((r, i) => {
      const day = dayOf(r);
      if (!day) return;
      let got;
      try {
        got = blocks(detailOf(r), String(r.Actividad || ''), String(r.Notas || ''));
      } catch (e) {
        return;
      }
      got.forEach((b, j) => {
        if (b.rpe === null || b.rpe >= MIN_RPE) out.push({ ...b, date: day, order: i * 1000 + j });
      });
    });
    return out.sort((a, b) => (a.date < b.date ? -1 : a.date > b.date ? 1 : a.order - b.order));
  }

  // ---------------------------------------------------------------- aprender de las sesiones anteriores
  function prior(part) {
    const i = part.indexOf(':'),
      kind = i < 0 ? part : part.slice(0, i),
      key = part.slice(i + 1);
    if (kind === 'base') return [Math.log(BASES[key]), SD_BASE];
    if (kind === 'variant') return INFO[key] ? [Math.log(INFO[key][1]), SD_VARIANT] : OTHER_VARIANT;
    return PRIORS[kind];
  }

  function features(b, rpe, weeks) {
    const f = {
      level: 1,
      [`base:${b.base}`]: 1,
      reps: (b.reps - 1) * b.size,
      prep: b.prep ? 1 : 0,
      rpe: (rpe || REF_RPE) - REF_RPE,
      weeks,
    };
    if (b.complex || b.key !== b.base) f[`${b.complex ? 'complex' : 'variant'}:${b.key}`] = 1;
    return f;
  }

  function fit(history, today) {
    const now = ord(today),
      ref = Math.min(now, Math.max(...history.map(h => ord(h.date))) + MAX_GAP);
    const rows = history.map(h => {
      const d = ord(h.date);
      return [features(h, h.rpe, (d - ref) / 7), Math.log(h.top), 0.5 ** ((now - d) / HALF_LIFE) / NOISE ** 2];
    });
    const names = [...new Set(rows.flatMap(([f]) => Object.keys(f)))].sort(),
      pos = Object.fromEntries(names.map((k, i) => [k, i])),
      pr = names.map(prior);
    const a = pr.map(([, sd], i) => names.map((_, j) => (i === j ? 1 / sd ** 2 : 0))),
      c = pr.map(([m, sd]) => m / sd ** 2);
    for (const [f, y, w] of rows)
      for (const [k, v] of Object.entries(f)) {
        c[pos[k]] += w * v * y;
        for (const [q, u] of Object.entries(f)) a[pos[k]][pos[q]] += w * v * u;
      }
    const s = solve(a, c);
    return { names, a, mean: Object.fromEntries(names.map((k, i) => [k, s[i]])) };
  }

  function predict(b, model, rpe) {
    const f = features(b, rpe, 0),
      x = model.names.map(k => f[k] || 0);
    const nuevo = Object.entries(f)
      .filter(([k]) => !(k in model.mean))
      .map(([k, v]) => [v, ...prior(k)]);
    const log =
      sum(
        Object.entries(f)
          .filter(([k]) => k in model.mean)
          .map(([k, v]) => v * model.mean[k]),
      ) + sum(nuevo.map(([v, m]) => v * m));
    const s = solve(model.a, x),
      vari = sum(x.map((p, i) => p * s[i])) + sum(nuevo.map(([v, , sd]) => (v * sd) ** 2)) + NOISE ** 2;
    return [Math.exp(log), Math.sqrt(vari)];
  }

  function usualRpe(history) {
    const got = history
      .filter(h => h.rpe !== null)
      .map(h => h.rpe)
      .slice(-12);
    return got.length ? pyRound(median(got) * 2) / 2 : REF_RPE;
  }

  const r25 = kg => pyRound(kg / 2.5) * 2.5;

  function ramp(top, n, history) {
    if (n < 2) return [r25(top)];
    const steps = [...history]
      .reverse()
      .filter(h => h.loads.length > 2)
      .map(h => [Math.abs(h.loads.length - n), (1 - h.loads[0] / h.top) / (h.loads.length - 1)]);
    let near = steps
      .filter(([gap]) => gap <= 1)
      .slice(0, 6)
      .map(s => s[1]);
    if (!near.length) near = steps.slice(0, 6).map(s => s[1]);
    if (!near.length) near = [START_STEP];
    const start = Math.max(Math.min(BAR, top), top * Math.max(0.5, 1 - median(near) * (n - 1)));
    return Array.from({ length: n }, (_, i) => r25(start + ((top - start) * i) / (n - 1)));
  }

  // ---------------------------------------------------------------- marcador de aciertos
  function width(done) {
    const z = done.map(x => Math.abs(x.error) / x.sd).sort((a, b) => a - b);
    return z.length < 5 ? RANGE_K_DEFAULT : Math.max(RANGE_K, z[Math.ceil(RANGE_Q * z.length) - 1]);
  }

  function forecast(b, model, rpe, w) {
    const [raw0, sd] = predict(b, model, rpe),
      kg = r25(raw0);
    return { estimate: kg, low: Math.floor(kg * Math.exp(-w * sd)), high: Math.ceil(kg * Math.exp(w * sd)), sd };
  }

  function backtest(history) {
    const out = [],
      days = [...new Set(history.map(h => h.date))].sort().slice(MIN_SESSIONS);
    for (const day of days) {
      const past = history.filter(h => h.date < day),
        model = fit(past, day),
        rpe = usualRpe(past),
        w = width(out),
        got = [];
      for (const b of history.filter(h => h.date === day)) {
        const f = forecast(b, model, rpe, w),
          same = past.filter(h => h.key === b.key && h.reps === b.reps).map(h => h.top);
        got.push({
          ...b,
          ...f,
          error: Math.log(b.top / f.estimate),
          hit: f.low <= b.top && b.top <= f.high,
          last: same.length ? same[same.length - 1] : null,
          seen: past.some(h => h.key === b.key),
          diff_pct: pyRound((b.top / f.estimate - 1) * 100),
          known: r25(predict(b, model, b.rpe || rpe)[0]),
          usual_rpe: rpe,
        });
      }
      out.push(...got);
    }
    return out;
  }

  const mae = (rows, key) =>
    rows.length ? pyRound(mean(rows.map(x => Math.abs(x[key || 'estimate'] / x.top - 1))) * 100) : null;

  function learn(history, today) {
    if (new Set(history.map(h => h.date)).size < MIN_SESSIONS)
      return { history, bt: [], model: null, width: RANGE_K_DEFAULT, usual: REF_RPE };
    const bt = backtest(history);
    return { history, bt, model: fit(history, today), width: width(bt), usual: usualRpe(history) };
  }

  function scoreboard(history, bt) {
    bt = bt || backtest(history);
    const sessions = new Set(history.map(h => h.date)).size,
      seen = bt.filter(x => x.seen),
      nuevo = bt.filter(x => !x.seen),
      out = { sessions, blocks: history.length, rows: [...bt].reverse(), n: 0 };
    if (!seen.length) return out;
    const again = seen.filter(x => x.last),
      clean = seen.filter(x => x.date >= CLEAN_FROM);
    return {
      ...out,
      n: seen.length,
      mae_pct: mae(seen),
      mae_kg: pyRound(mean(seen.map(x => Math.abs(x.estimate - x.top)))),
      inside: seen.filter(x => x.hit).length,
      known_mae_pct: mae(seen, 'known'),
      new: { n: nuevo.length, mae_pct: mae(nuevo) },
      repeat: { n: again.length, mae_pct: mae(again), last_mae_pct: mae(again, 'last') },
      clean: { n: clean.length, mae_pct: mae(clean), inside: clean.filter(x => x.hit).length },
      clean_from: CLEAN_FROM,
    };
  }

  // ---------------------------------------------------------------- estimar una sesión nueva
  function planned(e) {
    let v = e.scheme || e.reps_scheme || '';
    if (typeof v === 'string') {
      v = v
        .toLowerCase()
        .replace(/(?:\d{2,3}(?:[.,]\d+)?\s*-\s*)?\d+(?:[.,]\d+)?\s*%/g, ' ') // «5x3 70%»: el porcentaje no son reps
        .replace(
          /([x×]\s*)\(?\s*(\d+(?:\s*\+\s*\d+)+)(?!\d|\s*[x×+])\s*\)?/g, // «5x(2+1)»: complejo de 3 reps
          (_, x, sum) => x + sum.match(/\d+/g).reduce((a, b) => a + Number(b), 0),
        );
      v = /^[\d\sx×/,+-]*/.exec(v)[0];
      v = [...v.matchAll(/(\d+)(?:\s*[x×]\s*(\d+))?/g)].flatMap(([, a, b]) =>
        b ? Array(Math.min(Number(a), 30)).fill(Number(b)) : [Number(a)],
      );
    }
    if (!v.length && Array.isArray(e.sets))
      v = e.sets.filter(isDict).flatMap(s => Array(Math.trunc(num(s.count) || 1)).fill(s.reps || 1));
    if (!v.length && num(e.sets)) v = Array(Math.min(Math.trunc(e.sets), 30)).fill(e.reps || 1);
    return v.filter(r => num(r)).map(Math.trunc);
  }

  function estimate(detail, history, today, known) {
    const sessions = new Set(history.map(h => h.date)).size;
    if (sessions < MIN_SESSIONS) return { ok: false, why: `solo hay ${sessions} sesiones anteriores con cargas` };
    const know = known || learn(history, today),
      rpe = Math.max(num(detail.rpe) || know.usual, MIN_RPE);
    if (rpe > MAX_RPE) return { ok: false, why: 'es un máximo, y casi todas tus sesiones son a RPE 7' };
    const todo = [],
      unknown = [];
    (detail.exercises && detail.exercises.length ? detail.exercises : [detail]).filter(isDict).forEach((e, row) => {
      const lift = liftOf(parts(e.name));
      let reps = planned(e);
      if (!lift || !reps.length) {
        unknown.push(`${e.name || 'sin nombre'} (${lift ? 'faltan las series' : 'no es halterofilia con barra'})`);
        return;
      }
      reps = reps.map(r => rounds(r, lift));
      const last = reps.lastIndexOf(Math.min(...reps));
      todo.push({
        ...lift,
        reps: reps[last],
        scheme: schemeText(reps),
        until: last + 1,
        lighter: reps.length - last - 1,
        all: reps,
        row,
      });
    });
    if (!todo.length) return { ok: false, why: unknown.join('; ') || 'falta la lista de movimientos', unknown };
    const out = markPrep(todo).map(b => {
      const f = forecast(b, know.model, rpe, know.width),
        back = [...history].reverse(),
        same = back.filter(h => h.key === b.key);
      const near = [...same, ...back.filter(h => h.base === b.base && h.key !== b.key)];
      return {
        ...b,
        ...f,
        loads: ramp(f.estimate, b.until, history),
        first_time: !same.length,
        similar: near.slice(0, 3),
      };
    });
    return { ok: true, rpe, blocks: out, unknown, known: know };
  }

  // ---------------------------------------------------------------- solo en esta página
  /** Mejor carga levantada una vez con cada movimiento: suelta, o dentro de un complex. Cuentan también los tests. */
  function bestSingles(rows) {
    const best = {};
    for (const r of rows) {
      const day = dayOf(r);
      let d;
      try {
        d = detailOf(r);
      } catch (e) {
        continue;
      }
      if (!day || !['strength', 'mixed_strength'].includes(d.type)) continue;
      for (const [, pieces, sets] of raw(d)) {
        const lift = liftOf(pieces);
        if (!lift || (pieces.length === 1 && lift.complex)) continue;
        for (const s of sets) {
          const kg = num(s.load_kg),
            one = lift.complex || Math.trunc(num(s.reps) || 0) === 1;
          if (!kg || !one) continue;
          for (const [, name] of pieces) {
            const b = best[name],
              how = lift.complex ? 'complex' : 'single';
            if (
              INFO[name] &&
              (!b ||
                kg > b.kg ||
                (kg === b.kg && ((b.how === 'complex' && how === 'single') || (b.how === how && day > b.date))))
            )
              best[name] = { kg, date: day, how };
          }
        }
      }
    }
    return best;
  }

  /** Aproximaciones: el mismo reparto que en la última sesión parecida con las aproximaciones apuntadas. La barra vacía no se escala. */
  function warmup(block, first, history, opens) {
    const list = b => {
      const e = b.src || {},
        sets = (Array.isArray(e.warmup_sets) ? e.warmup_sets : []).filter(isDict);
      const loads = sets.length
        ? sets.map(s => num(s.load_kg))
        : (Array.isArray(e.warmup_loads_kg) ? e.warmup_loads_kg : []).map(num);
      return {
        loads: [...new Set(loads.filter(x => x && x < b.first))].sort((p, q) => p - q),
        reps: sets.map(s => num(s.reps)).filter(Boolean),
      };
    };
    const seen = history
      .map(b => ({ b, ...list(b) }))
      .filter(x => x.loads.length >= 2)
      .reverse();
    const pick =
      seen.find(x => x.b.key === block.key) ||
      seen.find(x => x.b.base === block.base) ||
      seen.find(x => family(x.b) === family(block));
    const out = first > BAR && (opens || !pick || pick.loads[0] <= BAR) ? [BAR] : [];
    for (const s of pick ? pick.loads.filter(x => x > BAR).map(x => x / pick.b.first) : [0.5, 0.7, 0.85]) {
      const kg = Math.round((s * first) / 5) * 5;
      if (kg < first && (!out.length || kg > out[out.length - 1])) out.push(kg);
    }
    return {
      loads: out,
      reps: pick && pick.reps.length ? median(pick.reps) : null,
      from: pick ? { date: pick.b.date, key: pick.b.key, loads: pick.loads, first: pick.b.first } : null,
    };
  }

  root.LIFT = {
    LIFTS,
    INFO,
    BASES,
    movement,
    parts,
    liftOf,
    blocks,
    raw,
    loadHistory,
    fit,
    predict,
    forecast,
    ramp,
    backtest,
    learn,
    scoreboard,
    planned,
    estimate,
    bestSingles,
    warmup,
    family,
    kgText,
    r25,
    schemeText,
    usualRpe,
    MIN_RPE,
    MAX_RPE,
    BAR,
    CLEAN_FROM,
  };
})(typeof window === 'undefined' ? globalThis : window);
