/* La página: guarda lo que hay en la pizarra, llama a los dos métodos (wod.js y halterofilia.js) y lo pinta. */
(() => {
  'use strict';
  const HOJA = {
    servidor: 'Google Sheets',
    tool: 'get_values',
    id: '1vbxls-yyBOs8_gAmp9ld2WI_Ss9jvXNMFbxV5TKWX_k',
    rango: 'RPE!A:H',
  };
  const { serie, dec, txt, miles, nuevo } = LEER,
    { sum, g, mmss } = WOD,
    $ = id => document.getElementById(id);

  // ---------------------------------------------------------------- piezas
  function el(tag, props, ...kids) {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(props || {})) {
      if (v === null || v === undefined || v === false) continue;
      if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
      else if (k === 'value' || k === 'selected' || k === 'disabled') e[k] = v;
      else if (k === 'style') for (const [n, x] of Object.entries(v)) e.style.setProperty(n, x);
      else e.setAttribute(k, v === true ? '' : v);
    }
    e.append(...kids.flat(3).filter(x => x !== null && x !== undefined && x !== false));
    return e;
  }
  const pon = (id, ...kids) => {
    const e = typeof id === 'string' ? $(id) : id;
    e.replaceChildren(...kids.flat(3).filter(Boolean));
    return e;
  };
  const dia = d => `${d.slice(8, 10)}/${d.slice(5, 7)}`;
  const kgs = x => LIFT.kgText(x);
  const dec1 = x => g(Math.round(x * 10) / 10).replace('.', ',');
  const mayus = s => (s ? s[0].toUpperCase() + s.slice(1) : s);
  const hoy = () => {
    const d = new Date();
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  };
  /** Cifras del reloj, con los segmentos apagados detrás. */
  const digito = (t, cls) =>
    el(
      'span',
      {
        class: `d ${cls || ''}`,
        role: 'img',
        'aria-label': String(t).replace(/!/g, '').replace('.', ','),
        'data-f': String(t).replace(/[0-9!-]/g, '8'),
      },
      String(t),
    );

  const NOMBRE = {
    burpee_pull: 'Burpee pull-up',
    burpee_box: 'Burpee box jump',
    burpee: 'Burpee',
    high_pull: 'SDHP',
    swing: 'KB swing',
    wall_walk: 'Wall walk',
    hspu: 'HSPU',
    devil_press: 'Devil press',
    man_maker: 'Man maker',
    db_clean_oh: 'DB hang clean + S2OH',
    db_clean: 'DB hang clean',
    db_snatch: 'DB snatch',
    db_thruster: 'DB thruster',
    db_push_press: 'DB push press',
    db_deadlift: 'DB peso muerto',
    step_up: 'Step up',
    cluster: 'Cluster',
    squat_snatch: 'Squat snatch',
    snatch: 'Power snatch',
    thruster: 'Thruster',
    clean_jerk: 'Clean & jerk',
    squat_clean: 'Squat clean',
    clean: 'Power clean',
    deadlift: 'Peso muerto',
    bench: 'Press de banca',
    push_press: 'Push press o jerk',
    press: 'Press de hombro',
    muscle_up: 'Muscle-up',
    c2b: 'C2B',
    rope_climb: 'Subida a la cuerda',
    pull_up: 'Dominada',
    t2b: 'T2B',
    box_jump: 'Box jump',
    wall_ball: 'Wall ball',
    lunge: 'Zancada',
    pistol: 'Pistol',
    bar_squat: 'Sentadilla con barra',
    air_squat: 'Air squat',
    squat: 'Sentadilla goblet',
    ghd: 'GHD sit-up',
    sit_up: 'Sit-up o V-sit',
    dip: 'Fondos',
    ring_row: 'Ring row',
    push_up: 'Flexiones',
    double_under: 'Double under',
    single_under: 'Comba simple',
    run: 'Carrera',
    row: 'Remo',
    ski: 'SkiErg',
    bike: 'Echo bike',
    farmer: 'Farmer carry',
    hs_walk: 'Caminar en pino',
    machine: 'Calorías en máquina',
  };
  const GRUPOS = [
    [
      'Barra',
      [
        'snatch',
        'squat_snatch',
        'clean',
        'squat_clean',
        'clean_jerk',
        'push_press',
        'thruster',
        'cluster',
        'deadlift',
        'bar_squat',
        'press',
        'bench',
      ],
    ],
    [
      'Mancuerna y kettlebell',
      [
        'db_snatch',
        'db_clean',
        'db_clean_oh',
        'db_thruster',
        'db_push_press',
        'db_deadlift',
        'devil_press',
        'man_maker',
        'swing',
        'high_pull',
        'squat',
        'lunge',
        'step_up',
      ],
    ],
    ['Barra de dominadas y anillas', ['pull_up', 'c2b', 'muscle_up', 't2b', 'ring_row', 'dip', 'rope_climb']],
    [
      'Sin material, balón y cajón',
      [
        'burpee',
        'burpee_box',
        'burpee_pull',
        'box_jump',
        'wall_ball',
        'hspu',
        'wall_walk',
        'push_up',
        'air_squat',
        'pistol',
        'sit_up',
        'ghd',
        'double_under',
        'single_under',
      ],
    ],
    ['Cardio', ['run', 'row', 'bike', 'ski', 'farmer', 'hs_walk', 'machine']],
  ];
  const REF = Object.fromEntries(WOD.MOVES.map(m => [m[0], m[4]]));
  const DOBLE = new Set([
    'db_clean_oh',
    'db_clean',
    'db_snatch',
    'db_thruster',
    'db_push_press',
    'db_deadlift',
    'devil_press',
    'man_maker',
    'lunge',
  ]); // pueden llevar dos mancuernas
  const MIDE = Object.fromEntries(
    WOD.CARDIO.filter(c => c[0] !== 'lunge').map(c => [c[0], [c[3] && 'm', c[4] && 'cal'].filter(Boolean)]),
  );
  const FACIL = {
    muscle_up: 'c2b',
    c2b: 'pull_up',
    pull_up: 'ring_row',
    hspu: 'push_up',
    t2b: 'sit_up',
    squat_snatch: 'snatch',
    rope_climb: 'pull_up',
    wall_walk: 'push_up',
    pistol: 'air_squat',
    double_under: 'single_under',
    burpee_pull: 'burpee',
    burpee_box: 'burpee',
  };

  // ---------------------------------------------------------------- estado y datos
  let S = {
    tab: 'wod',
    wod: { versiones: [{ nombre: 'Rx', w: nuevo() }], activa: 0, meta: null, ejemplo: null },
    hal: { rpe: null, bloques: [], ejemplo: null, ref: '' },
  };
  let D = null,
    sample = null,
    mcp = null,
    parar = null,
    leida = null,
    maxFotos = 4,
    reintento = false,
    directa = false;
  const W = () => S.wod.versiones[S.wod.activa].w;
  const guardar = () => {
    try {
      localStorage.setItem('calculadora-v1', JSON.stringify(S));
    } catch (e) {
      /* sin memoria en este navegador */
    }
  };

  function usar(filas) {
    const wh = WOD.loadHistory(filas),
      wp = WOD.loadHistory(filas, null, true),
      lh = LIFT.loadHistory(filas),
      usos = {};
    for (const h of wh)
      for (const x of WOD.linesOf(h.detail)) {
        const got = WOD.line(
          x,
          Array.isArray(x.reps_scheme) ? x.reps_scheme[0] : x.reps || x.distance_m || x.calories || 1,
        );
        if (!got) continue;
        const u = (usos[got.key] = usos[got.key] || { n: 0, kg: null, imp: 1, reps: null }),
          imp = x.implements === 2 ? 2 : 1;
        u.n++;
        if (x.load_kg) {
          u.kg = x.load_kg / imp;
          u.imp = imp;
        }
        if (x.reps || x.distance_m || x.calories) u.reps = x.reps || x.distance_m || x.calories;
      }
    D = {
      filas,
      wh,
      wp,
      lh,
      wk: WOD.learn(wh, wp),
      lk: LIFT.learn(lh, hoy()),
      singles: LIFT.bestSingles(filas),
      usos,
      antes: {},
    };
  }
  /** Lo que se sabía antes de un WOD o una sesión suyos, para enseñarlos como ejemplo sin hacer trampa. */
  const sabeWod = () => {
    const x = S.wod.ejemplo;
    if (!x) return D.wk;
    const es = h => h.activity_id === x.id && h.date === x.date,
      i = D.wp.some(es) ? D.wh.filter(h => h.date < x.date).length : D.wh.findIndex(es);
    if (i < WOD.MIN_WODS) return D.wk;
    const pares = D.wp.filter(h => h.date < x.date);
    return (D.antes['w' + i] = D.antes['w' + i] || WOD.learn(D.wh.slice(0, i), pares));
  };
  const sabeHal = () => {
    const x = S.hal.ejemplo;
    if (!x) return D.lk;
    const past = D.lh.filter(h => h.date < x.date);
    return (D.antes['h' + x.date] = D.antes['h' + x.date] || LIFT.learn(past, x.date));
  };

  // ---------------------------------------------------------------- de la pizarra al método
  const detalle = w => ({
    ...enIndividual(w),
    ...(w.pair ? { team: 'parejas', split: 'a repartir', partner_pace: w.partner } : {}),
  });
  function enIndividual(w) {
    const comun = w.format === 'series' ? serie(w.scheme) : null;
    const una = (x, q, set, row) => {
      const o = { name: x.name || 'movimiento', row };
      if (x.key) o.key = x.key;
      if (x.sec) o.sec = x.sec;
      if (set !== null) o.set = set;
      if (x.unit === 'm') o.distance_m = q;
      else if (x.unit === 'cal') o.calories = q;
      else o.reps = q;
      const kg = REF[x.key] ? dec(x.kg) : null;
      if (kg) o.load_kg = kg * (DOBLE.has(x.key) && x.imp === 2 ? 2 : 1);
      return o;
    };
    if (w.format === 'series') {
      const n = Math.max(0, comun ? comun.length : 0, ...w.items.map(x => (serie(x.qty) || []).length)),
        out = [];
      for (let i = 0; i < n; i++)
        w.items.forEach((x, row) => {
          const own = serie(x.qty),
            q = own ? own[i] : dec(miles(x.qty)) || (comun && comun[i]);
          if (q) out.push(una(x, q, i, row));
        });
      return { type: 'metcon', format: 'For time', time_cap_minutes: dec(w.cap) || undefined, prescribed_round: out };
    }
    const filas = w.items.map((x, row) => una(x, dec(miles(x.qty)), null, row));
    if (w.format === 'amrap')
      return { type: 'metcon', format: 'AMRAP', duration_minutes: dec(w.min) || undefined, prescribed_round: filas };
    const cap = { time_cap_minutes: dec(w.cap) || undefined, prescribed_round: filas };
    return w.format === 'rondas'
      ? { type: 'metcon', format: 'RFT', rounds: Math.trunc(dec(w.rounds) || 0) || undefined, ...cap }
      : { type: 'metcon', format: 'For time', ...cap };
  }

  /** Qué le falta a la pizarra, en una frase; null si está completa. */
  function falta(w) {
    if (!w.items.length) return 'Sube una captura o una foto de la pizarra, escríbela o añade los movimientos.';
    if (w.format === 'amrap' && !dec(w.min)) return 'Falta cuántos minutos dura el AMRAP.';
    if (w.format === 'rondas' && !dec(w.rounds)) return 'Falta cuántas rondas son.';
    const raro = w.items.find(x => !x.key && !x.sec);
    if (raro) return `No reconozco «${raro.name || 'un movimiento'}»: tócalo y elige uno parecido.`;
    const sin = w.items.find(x => !dec(miles(x.qty)) && !serie(x.qty) && !(w.format === 'series' && serie(w.scheme)));
    if (sin)
      return w.format === 'series'
        ? 'Falta el esquema de repeticiones, por ejemplo 21-15-9.'
        : `Falta cuántas repeticiones de ${sin.name}.`;
    return null;
  }

  function calcular(w, sabe) {
    const no = falta(w);
    if (no) return { ok: false, why: no };
    const e = WOD.estimate(detalle(w), sabe.history, sabe);
    return e.ok ? e : { ok: false, why: mayus(e.why) + '.' };
  }

  function desdeWod(h) {
    const d = h.detail,
      p = WOD.plan(d),
      L = WOD.linesOf(d),
      w = nuevo(),
      sch = L.filter(x => Array.isArray(x.reps_scheme)).map(x => x.reps_scheme);
    const m = /\d+(?:-\d+){1,}/.exec(WOD.plain(d.format)),
      comun = Array.isArray(d.prescribed_rounds)
        ? d.prescribed_rounds
        : m
          ? m[0].split('-').map(Number)
          : sch[0] || null;
    w.format = p.kind === 'amrap' ? 'amrap' : p.sets ? 'series' : p.n > 1 ? 'rondas' : 'tiempo';
    if (p.limit) w[p.kind === 'amrap' ? 'min' : 'cap'] = txt(p.limit / 60);
    if (p.n > 1) w.rounds = String(p.n);
    w.pair = WOD.shared(d);
    w.partner = (w.pair && d.partner_pace) || 1;
    if (p.sets && comun) w.scheme = comun.join('-');
    w.items = L.map(x => {
      const own = Array.isArray(x.reps_scheme) ? x.reps_scheme.join('-') : null,
        unit = x.distance_m ? 'm' : x.calories ? 'cal' : 'reps',
        got = WOD.line(x, own ? x.reps_scheme[0] : x.reps || (unit === 'reps' ? 1 : null)),
        key = got ? got.key : null,
        imp = x.implements === 2 && DOBLE.has(key) ? 2 : 1;
      return {
        key,
        name: String(x.name),
        qty: own ? (own === w.scheme ? '' : own) : txt(x.distance_m || x.calories || x.reps),
        unit,
        kg: x.load_kg && REF[key] ? txt(x.load_kg / imp) : '',
        imp,
        sec: null,
      };
    });
    return w;
  }
  function ponerWod(h, auto) {
    S.wod = {
      versiones: [{ nombre: 'Rx', w: desdeWod(h) }],
      activa: 0,
      meta: null,
      ejemplo: { id: h.activity_id, date: h.date, result: h.result, auto },
    };
  }
  function ponerSesion(date, auto) {
    const b = D.lh.filter(h => h.date === date);
    S.hal = {
      ...S.hal,
      rpe: null,
      ejemplo: { date, results: b.map(x => x.result), auto },
      bloques: b.map(x => ({
        name: x.key,
        scheme: x.scheme.includes('x') ? x.scheme : x.scheme.replace(/-/g, '/'),
        pct: '',
      })),
    };
  }

  // ---------------------------------------------------------------- reloj de LED
  function pista(lo, hi, pos, a, b) {
    return [
      el(
        'div',
        { class: 'pista', 'aria-hidden': 'true' },
        el('i'),
        el('b', { style: { 'inset-inline-start': `${Math.min(97, Math.max(3, ((pos - lo) / (hi - lo)) * 100))}%` } }),
      ),
      el('div', { class: 'extremos' }, el('span', {}, a), el('span', {}, b)),
    ];
  }
  function ledWod(e) {
    if (!e.ok)
      return pon(
        'led',
        el('div', { class: 'cifras' }, el('div', { class: 'cifra' }, digito('--:--'))),
        el('p', { class: 'led-txt', style: { 'padding-bottom': '20px' } }, e.why),
      );
    const r = e.reach,
      cif = [],
      c = (d, cls, label) => cif.push(el('div', { class: 'cifra' }, digito(d, cls), el('span', {}, label)));
    if (r.finished) c(mmss(r.seconds), '', 'minutos');
    else {
      const reps = sum(r.part.filter(x => x[0] === 'reps').map(x => x[1])),
        otros = ['m', 'cal'].map(u => [u, sum(r.part.filter(x => x[0] === u).map(x => x[1]))]).filter(x => x[1]);
      if (e.kind === 'amrap' || e.rounds > 1) c(r.rounds, 'az', r.rounds === 1 ? 'ronda' : 'rondas');
      for (const [u, q] of otros) c(q, '', u === 'm' ? 'metros' : 'calorías');
      if (reps || !otros.length)
        c(
          reps,
          '',
          e.kind === 'time' && e.rounds === 1 && e.plan.round.every(x => x.unit === 'reps')
            ? `de ${g(sum(e.plan.round.map(x => x.qty)))} reps`
            : reps === 1
              ? 'rep'
              : 'reps',
        );
    }
    const one = r.one,
      fast = one * Math.exp(-e.half),
      slow = one * Math.exp(e.half),
      lim = e.limit,
      n = e.rounds;
    let extra;
    if (e.kind === 'amrap') {
      const f = x => g(WOD.pyRound(x * 2) / 2).replace('.', ',');
      extra = pista(lim / slow, lim / fast, lim / one, `${f(lim / slow)} rondas`, `${f(lim / fast)} rondas`);
    } else {
      const f = x =>
        lim && x > lim ? `sin acabar, ${WOD.pyRound((lim / x) * 100)} %` : mmss(10 * WOD.pyRound(x / 10));
      extra = pista(fast * n, slow * n, one * n, f(fast * n), f(slow * n));
    }
    const sin = e.kind === 'time' && !r.finished ? `Lo normal sería no acabar en ${mmss(lim)}. ` : '';
    pon(
      'led',
      el(
        'div',
        {
          class: 'cifras',
          style: { '--n': String(sum(cif.map(x => x.firstChild.textContent.length))), '--g': String(cif.length) },
        },
        cif,
      ),
      el(
        'p',
        { class: 'led-txt' },
        sin,
        e.pair ? 'Los dos juntos acabáis normalmente entre:' : '8 de cada 10 veces acabas entre:',
      ),
      extra,
    );
  }

  // ---------------------------------------------------------------- pestaña WOD
  let filasUi = [];
  const RITMOS = [
    [1.2, 'Más lenta'],
    [1, 'Como yo'],
    [0.8, 'Más rápida'],
  ];
  function cambioWod(repinta) {
    S.wod.ejemplo = null;
    $('w-ejemplo').hidden = true;
    if (repinta) pintarTablero();
    pintarWod();
    guardar();
  }
  function pintarTablero() {
    const w = W(),
      campo = (k, label, cls, modo) =>
        el(
          'label',
          {},
          label[0],
          el('input', {
            value: w[k],
            class: cls,
            inputmode: modo || 'decimal',
            'aria-label': label[2],
            placeholder: k === 'scheme' ? '21-15-9' : k === 'cap' ? '–' : '',
            autocomplete: 'off',
            oninput: ev => {
              w[k] = ev.target.value;
              cambioWod();
            },
          }),
          label[1],
        );
    const FORMATOS = {
      amrap: ['AMRAP', 4.6],
      rondas: ['Rondas por tiempo', 9.8],
      series: ['Por series', 6],
      tiempo: ['Una vez, por tiempo', 10.4],
    };
    const cab = el(
      'div',
      { class: 'cab' },
      el(
        'select',
        {
          'aria-label': 'Formato del WOD',
          style: { width: `${FORMATOS[w.format][1]}em` },
          onchange: ev => {
            w.format = ev.target.value;
            S.wod.meta = null;
            cambioWod(true);
          },
        },
        Object.entries(FORMATOS).map(([v, [t]]) => el('option', { value: v, selected: v === w.format }, t)),
      ),
    );
    if (w.format === 'amrap') cab.append(campo('min', ['', 'min', 'Minutos']));
    if (w.format === 'rondas') cab.append(campo('rounds', ['', 'rondas', 'Rondas'], '', 'numeric'));
    if (w.format === 'series') cab.append(campo('scheme', ['', '', 'Esquema de repeticiones'], 'larga', 'text'));
    if (w.format !== 'amrap') cab.append(campo('cap', ['tope', 'min', 'Tope en minutos']));
    const pareja = el(
      'div',
      { class: 'duo' },
      el(
        'button',
        {
          'aria-pressed': String(!!w.pair),
          onclick: () => {
            w.pair = !w.pair;
            w.partner = 1;
            cambioWod(true);
          },
        },
        'Por parejas',
      ),
      w.pair && [
        el(
          'p',
          {},
          'A repartir: trabaja uno mientras el otro descansa. Pon las cantidades de los dos y cómo va tu pareja:',
        ),
        el(
          'div',
          { class: 'ritmo', role: 'group', 'aria-label': 'Cómo va tu pareja' },
          RITMOS.map(([v, t]) =>
            el(
              'button',
              {
                'aria-pressed': String(w.partner === v),
                onclick: () => {
                  w.partner = v;
                  cambioWod(true);
                },
              },
              t,
            ),
          ),
        ),
        w.partner !== 1 &&
          el(
            'p',
            {},
            `Cuento que tarda un 20 % ${w.partner > 1 ? 'más' : 'menos'} que tú. Como hace la mitad, el tiempo cambia un 10 %.`,
          ),
      ],
    );
    filasUi = w.items.map((x, i) => {
      const info = el('span'),
        kg =
          REF[x.key] &&
          el(
            'label',
            { class: 'kg' },
            el('input', {
              value: x.kg,
              inputmode: 'decimal',
              'aria-label': `Kilos de ${x.name}`,
              placeholder: txt(REF[x.key] / (x.key === 'db_deadlift' ? 2 : 1)),
              autocomplete: 'off',
              oninput: ev => {
                x.kg = ev.target.value;
                cambioWod();
              },
            }),
            'kg',
          );
      const mas = el(
        'div',
        { class: 'mas' },
        info,
        kg,
        DOBLE.has(x.key) &&
          el(
            'button',
            {
              onclick: () => {
                x.imp = x.imp === 2 ? 1 : 2;
                cambioWod(true);
              },
              'aria-label': `Cambiar entre una y dos mancuernas en ${x.name}`,
            },
            x.imp === 2 ? '2 mancuernas' : '1 mancuerna',
          ),
        MIDE[x.key] &&
          el(
            'button',
            {
              disabled: MIDE[x.key].length < 2,
              onclick: () => {
                x.unit = x.unit === 'm' ? 'cal' : 'm';
                cambioWod(true);
              },
              'aria-label': `Cambiar entre metros y calorías en ${x.name}`,
            },
            x.unit === 'm' ? 'metros' : 'calorías',
          ),
        !MIDE[x.key] && x.unit !== 'reps' && el('span', {}, x.unit === 'm' ? 'metros' : 'calorías'),
      );
      const li = el(
        'li',
        {},
        el('input', {
          value: x.qty,
          inputmode: w.format === 'series' ? 'text' : 'decimal',
          'aria-label': `Cantidad de ${x.name}`,
          placeholder: w.format === 'series' ? 'igual' : '0',
          autocomplete: 'off',
          oninput: ev => {
            x.qty = ev.target.value;
            cambioWod();
          },
        }),
        el(
          'button',
          { class: 'nom', onclick: () => elegirMov(i), 'aria-label': `Cambiar ${x.name}` },
          x.name || 'Elige movimiento',
        ),
        el(
          'button',
          {
            class: 'x',
            'aria-label': `Quitar ${x.name}`,
            onclick: () => {
              w.items.splice(i, 1);
              cambioWod(true);
            },
          },
          '×',
        ),
        mas,
      );
      return { li, info };
    });
    const ej = S.wod.ejemplo;
    $('w-ejemplo').hidden = !ej;
    if (ej)
      pon(
        'w-ejemplo',
        el('b', {}, `De ejemplo, tu WOD del ${dia(ej.date)}. `),
        `${w.pair ? 'Hicisteis' : 'Hiciste'} ${ej.result}. Todo está calculado como si fuera ese día.`,
      );
    pon(
      'w-tablero',
      cab,
      pareja,
      el(
        'ul',
        { class: 'filas' },
        filasUi.map(f => f.li),
      ),
      el(
        'div',
        { class: 'pie' },
        el('button', { onclick: () => elegirMov(null) }, 'Añadir movimiento'),
        w.items.length > 0 &&
          el(
            'button',
            {
              class: 'liso',
              onclick: () => {
                S.wod = { versiones: [{ nombre: 'Rx', w: nuevo() }], activa: 0, meta: null, ejemplo: null };
                avisar();
                pintarTablero();
                pintarWod();
                guardar();
              },
            },
            'Borrar la pizarra',
          ),
      ),
    );
  }

  /** Marcas del reloj: fin de cada ronda, de cada serie o de cada movimiento. */
  function hitos(e) {
    const p = e.plan,
      s = p.round.map(x => x.sec * WOD.pace(e.model, x.key)),
      one = sum(s),
      out = [];
    if (p.kind === 'amrap' || p.n > 1) {
      const n = p.kind === 'amrap' ? Math.floor(p.limit / one + 1e-9) : p.n;
      for (let i = 1; i <= Math.min(n, 60); i++) out.push([`Ronda ${i}`, i * one]);
      if (!out.length) out.push(['Primera ronda', one]);
      return { tipo: 'rondas', lista: out };
    }
    const sets = [...new Set(p.round.map(x => x.set))];
    let t = 0;
    if (sets.length > 1) {
      for (const k of sets) {
        const idx = p.round.map((x, i) => i).filter(i => p.round[i].set === k),
          q = [...new Set(idx.map(i => p.round[i].qty))];
        t += sum(idx.map(i => s[i]));
        out.push([q.length === 1 ? `Serie de ${g(q[0])}` : `Serie ${k + 1}`, t]);
      }
      return { tipo: 'series', lista: out };
    }
    p.round.forEach((x, i) => {
      t += s[i];
      out.push([`${g(x.qty)}${x.unit === 'reps' ? '' : ' ' + x.unit} ${x.name}`, t]);
    });
    return { tipo: 'movimientos', lista: out };
  }

  /** Cuánto hay que acelerar para una marca. ratio < 1: más rápido de lo previsto. */
  function meta(e) {
    const m = S.wod.meta;
    if (!m) return null;
    const p = e.plan,
      s = p.round.map(x => x.sec * WOD.pace(e.model, x.key)),
      one = sum(s);
    let need, texto;
    if (p.kind === 'amrap') {
      const r = dec(m.a) || 0;
      let reps = dec(m.b) || 0,
        f = 0;
      for (let i = 0; i < p.round.length && reps > 0; i++) {
        if (p.round[i].unit !== 'reps') {
          f += s[i]; // una carrera o unas calorías ya pasadas cuentan enteras y no gastan reps sueltas
          continue;
        }
        const q = Math.min(reps, p.round[i].qty);
        f += (s[i] * q) / p.round[i].qty;
        reps -= q;
      }
      if (!r && !f) return null;
      need = p.limit / (r + f / one);
      texto = `${g(r)} ${r === 1 ? 'ronda' : 'rondas'}${dec(m.b) ? ` + ${g(dec(m.b))} reps` : ''}`;
    } else {
      const q = /^(\d{1,3})(?:[:.,'](\d{1,2}))?$/.exec(String(m.a || '').trim());
      if (!q || !(Number(q[1]) || Number(q[2]))) return null;
      const t = Number(q[1]) * 60 + Number(q[2] || 0);
      need = t / p.n;
      texto = `acabar en ${mmss(t)}`;
    }
    const ratio = need / one,
      pct = Math.round((1 / ratio - 1) * 100),
      veces = e.bt.filter(x => x.error <= Math.log(ratio)).length;
    return { ratio, need, texto, pct, veces, de: e.bt.length, dentro: Math.abs(Math.log(ratio)) <= e.half };
  }

  function pintarWod() {
    const w = W(),
      sabe = sabeWod(),
      e = calcular(w, sabe);
    if (S.tab === 'wod') {
      ledWod(e);
      $('fija').textContent = e.ok ? `${mayus(e.estimate)} · ${e.range}` : e.why;
    }
    const por = {};
    if (e.ok)
      e.plan.round.forEach(x => {
        por[x.row] = (por[x.row] || 0) + x.sec * WOD.pace(e.model, x.key);
      });
    filasUi.forEach((f, i) => {
      const x = w.items[i];
      if (!x) return;
      const mal =
        !x.key && !x.sec
          ? 'Tócalo y elige uno parecido'
          : !dec(miles(x.qty)) && !serie(x.qty) && !(w.format === 'series' && serie(w.scheme))
            ? 'Falta la cantidad'
            : null;
      f.info.className = mal ? 'mal' : '';
      f.info.textContent = mal || (e.ok && !e.seen.has(x.key) ? 'Sin datos tuyos: menos fiable' : '');
      f.info.hidden = !f.info.textContent;
      f.info.parentElement.hidden = f.info.hidden && f.info.parentElement.children.length === 1;
    });
    if (!e.ok) {
      pon('w-versiones');
      pon('w-reloj');
      pon('w-parecidos');
      pintarAciertos();
      return;
    }
    pintarVersiones(sabe);
    pintarReloj(e, por);
    pintarParecidos(e);
    pintarAciertos();
  }

  // --- versiones
  const redondo = (kg, x) => {
    const paso =
      x.key === 'wall_ball'
        ? [4, 6, 7, 9]
        : x.key === 'swing' || x.key === 'high_pull'
          ? [8, 12, 16, 20, 24, 28, 32]
          : null;
    return paso ? paso.reduce((a, b) => (Math.abs(b - kg) < Math.abs(a - kg) ? b : a)) : Math.round(kg / 2.5) * 2.5;
  };
  const copia = (w, f) => {
    const c = JSON.parse(JSON.stringify(w));
    c.items.forEach(f || (() => {}));
    return c;
  };
  function nueva(nombre, f) {
    const usados = S.wod.versiones.map(v => v.nombre),
      de = usados[S.wod.activa],
      base = de === 'Rx' || nombre === 'Copia' ? nombre : `${de}, ${nombre.toLowerCase()}`;
    let n = base,
      i = 2;
    while (usados.includes(n)) n = `${base} (${i++})`;
    S.wod.versiones.push({ nombre: n, w: copia(W(), f) });
    S.wod.activa = S.wod.versiones.length - 1;
    pintarTablero();
    pintarWod();
    guardar();
  }
  function pintarVersiones(sabe) {
    const w = W(),
      V = S.wod.versiones,
      dosDb = w.items.some(x => DOBLE.has(x.key) && x.imp !== 2),
      unaDb = w.items.some(x => DOBLE.has(x.key) && x.imp === 2),
      peso = w.items.some(x => REF[x.key] && dec(x.kg)),
      facil = w.items.some(x => FACIL[x.key]);
    const presets =
      V.length < 5 &&
      el(
        'div',
        { class: 'presets' },
        dosDb &&
          el(
            'button',
            {
              onclick: () =>
                nueva('Dos mancuernas', x => {
                  if (DOBLE.has(x.key)) x.imp = 2;
                }),
            },
            'Con 2 mancuernas',
          ),
        unaDb &&
          el(
            'button',
            {
              onclick: () =>
                nueva('Una mancuerna', x => {
                  x.imp = 1;
                }),
            },
            'Con 1 mancuerna',
          ),
        peso &&
          el(
            'button',
            {
              onclick: () =>
                nueva('Menos peso', x => {
                  if (REF[x.key] && dec(x.kg)) x.kg = txt(redondo(dec(x.kg) * 0.8, x));
                }),
            },
            'Un 20 % menos de peso',
          ),
        facil &&
          el(
            'button',
            {
              onclick: () =>
                nueva('Más fácil', x => {
                  if (FACIL[x.key]) {
                    x.key = FACIL[x.key];
                    x.name = NOMBRE[x.key];
                  }
                }),
            },
            'Gimnásticos más fáciles',
          ),
        el('button', { onclick: () => nueva('Copia') }, 'Copiar y cambiar a mano'),
      );
    const tabla =
      V.length > 1 &&
      el(
        'table',
        {},
        el(
          'thead',
          {},
          el(
            'tr',
            {},
            ['Versión', 'Estimación', w.format === 'amrap' || w.format === 'rondas' ? 'Ronda' : 'Sin tope', ''].map(t =>
              el('th', { scope: 'col' }, t),
            ),
          ),
        ),
        el(
          'tbody',
          {},
          V.map((v, i) => {
            const x = calcular(v.w, sabe),
              sel = i === S.wod.activa;
            return el(
              'tr',
              { class: sel ? 'ahora' : null },
              el(
                'td',
                {},
                sel
                  ? v.nombre
                  : el(
                      'button',
                      {
                        class: 'liso',
                        onclick: () => {
                          S.wod.activa = i;
                          pintarTablero();
                          pintarWod();
                          guardar();
                        },
                      },
                      v.nombre,
                    ),
              ),
              el('td', {}, x.ok ? x.estimate : 'Incompleta'),
              el('td', {}, x.ok ? mmss(x.round_seconds) : '–'),
              el(
                'td',
                {},
                el(
                  'button',
                  {
                    class: 'liso',
                    'aria-label': `Quitar la versión ${v.nombre}`,
                    onclick: () => {
                      V.splice(i, 1);
                      S.wod.activa = Math.max(0, Math.min(S.wod.activa - (i <= S.wod.activa ? 1 : 0), V.length - 1));
                      pintarTablero();
                      pintarWod();
                      guardar();
                    },
                  },
                  '×',
                ),
              ),
            );
          }),
        ),
      );
    pon(
      'w-versiones',
      el('h2', {}, 'Comparar versiones'),
      V.length > 1
        ? [
            tabla,
            el(
              'p',
              { class: 'nota', style: { 'margin-top': '8px' } },
              'La pizarra de arriba enseña la que está en negrita.',
            ),
          ]
        : el('p', { class: 'nota' }, 'Añade otra forma de hacerlo y compáralas.'),
      presets,
    );
  }

  // --- reloj por rondas y ritmo para una marca
  /** Lo que le toca de un movimiento si lo reparten a medias. */
  const mitad = (e, row) => {
    const q = sum(e.plan.round.filter(x => x.row === row).map(x => x.qty)) / 2;
    return ` ${Number.isInteger(q) ? g(q) : `${Math.floor(q)} o ${Math.ceil(q)}`} cada uno`;
  };
  function pintarReloj(e, por) {
    const w = W(),
      h = hitos(e),
      t = sum(Object.values(por)),
      m = meta(e),
      ronda = h.tipo === 'rondas',
      filas = w.items.map((x, i) => [x, i]).filter(([, i]) => por[i]);
    const barra = el(
      'div',
      { class: 'barra', role: 'img', 'aria-label': filas.map(([x, i]) => `${x.name} ${mmss(por[i])}`).join(', ') },
      filas.map(([, i]) => el('i', { style: { '--c': `var(--c${i % 8})`, flex: `${por[i]} 0 0` } })),
    );
    const ley = el(
      'ul',
      { class: `leyenda${m ? ' con' : ''}` },
      filas.map(([x, i]) =>
        el(
          'li',
          {},
          el('i', { style: { '--c': `var(--c${i % 8})` } }),
          el('span', {}, x.name, e.pair && el('small', {}, mitad(e, i))),
          el('b', {}, mmss(por[i])),
          m && el('span', { class: 'meta' }, mmss(por[i] * m.ratio)),
        ),
      ),
    );
    const cab = el(
      'p',
      { style: { 'margin-bottom': '6px' } },
      ronda ? 'Una ronda ' : 'Todo el WOD ',
      e.pair ? 'os lleva ' : 'te lleva ',
      el('b', {}, mmss(t)),
      e.pair ? ` entre los dos. Tú solo tardarías ${mmss(t / e.pair.factor)}.` : ', con tus descansos.',
    );
    const focus = document.activeElement && document.activeElement.dataset ? document.activeElement.dataset.meta : null;
    const inp = (k, label, ph) =>
      el('input', {
        value: (S.wod.meta || {})[k] || '',
        'data-meta': k,
        placeholder: ph,
        inputmode: 'text',
        'aria-label': label,
        autocomplete: 'off',
        oninput: ev => {
          S.wod.meta = { ...(S.wod.meta || {}), [k]: ev.target.value };
          if (!S.wod.meta.a && !S.wod.meta.b) S.wod.meta = null;
          pintarReloj(e, por);
          guardar();
        },
      });
    const pide =
      e.kind === 'amrap'
        ? [
            'Quiero',
            inp('a', 'Rondas que quieres', String(e.reach.rounds + 1)),
            'rondas +',
            inp('b', 'Repeticiones sueltas', '0'),
            'reps',
          ]
        : [
            'Quiero acabar en',
            inp(
              'a',
              'Tiempo que quieres, en minutos y segundos',
              mmss(Math.min(e.limit || 1e9, t * (ronda ? e.rounds : 1)) * 0.95),
            ),
          ];
    const dice =
      m &&
      el(
        'p',
        {},
        el('b', {}, mayus(m.texto)),
        ': ',
        ronda ? `${mmss(m.need)} por ronda, ` : '',
        Math.abs(m.pct) < 1
          ? 'justo lo previsto.'
          : `un ${Math.abs(m.pct)} % más ${m.pct > 0 ? 'rápido' : 'lento'} de lo previsto. `,
        m.pct > 0 &&
          !e.pair &&
          (m.veces
            ? `En ${m.veces} de tus ${m.de} WOD mejoraste lo previsto al menos en eso.`
            : `En ninguno de tus ${m.de} WOD has mejorado tanto lo previsto.`),
      );
    const lim = e.limit || Infinity,
      celda = ([label, s]) =>
        el(
          'p',
          { class: s > lim + 0.5 ? 'fuera' : null },
          el('span', {}, label),
          digito(mmss(s).padStart(5, '!'), 'mini'),
          m && digito(mmss(s * m.ratio).padStart(5, '!'), 'mini az'),
        );
    const lista =
      h.lista.length > 24 ? h.lista.filter((_, i) => (i + 1) % Math.ceil(h.lista.length / 20) === 0) : h.lista;
    pon(
      'w-reloj',
      el(
        'h2',
        {},
        h.tipo === 'rondas' ? 'Reloj por rondas' : h.tipo === 'series' ? 'Reloj por series' : 'Reloj por movimientos',
      ),
      cab,
      barra,
      ley,
      el('div', { class: 'marca' }, pide),
      dice,
      el('div', { class: `panel-led${h.tipo === 'movimientos' || m ? ' una' : ''}` }, lista.map(celda)),
      el(
        'p',
        { class: 'claves' },
        el('span', {}, el('i'), 'Previsto, al acabar'),
        m && el('span', {}, el('i', { class: 'az' }), 'Para tu marca'),
      ),
      el(
        'p',
        { class: 'nota', style: { 'margin-top': '6px' } },
        'Va a ritmo constante. Lo normal es ir algo más rápido al principio y más lento al final.',
      ),
    );
    if (focus) {
      const n = document.querySelector(`[data-meta="${focus}"]`);
      if (n) {
        n.focus();
        n.setSelectionRange(n.value.length, n.value.length);
      }
    }
  }

  // --- parecidos y qué te frenó
  const frenos = d =>
    []
      .concat(d.limiting_factor || [])
      .map(String)
      .filter(Boolean);
  const rx = d => {
    const p = d.performed || {};
    return p.rx === true ? 'Rx' : p.rx === false ? 'escalado' : null;
  };
  /** Un WOD suyo ya hecho, con lo que le costó y un botón para ponerlo en la pizarra. */
  const ficha = (h, nota) =>
    el(
      'li',
      {},
      el('p', {}, el('b', {}, dia(h.date)), ' ', h.title.replace(/^WOD\s+(parejas\s+)?/, '')),
      el(
        'p',
        { class: 'res' },
        mayus(h.result),
        h.rpe ? `, RPE ${g(h.rpe).replace('.', ',')}` : '',
        rx(h.detail) ? `, ${rx(h.detail)}` : '',
      ),
      el('p', { class: 'nota' }, nota, frenos(h.detail).length ? ` Te frenó: ${frenos(h.detail).join(' y ')}.` : ''),
      el(
        'button',
        {
          class: 'liso',
          onclick: () => {
            ponerWod(h);
            todoWod();
          },
        },
        'Ponerlo en la pizarra',
      ),
    );
  function pintarParecidos(e) {
    const antes = h => !(S.wod.ejemplo && S.wod.ejemplo.date <= h.date),
      con = [...D.wh, ...D.wp].filter(h => frenos(h.detail).length),
      claves = new Set(e.plan.round.map(x => x.key)),
      toca = con.filter(h => Object.keys(h.work).some(k => claves.has(k)) && antes(h)),
      pares = D.wp.filter(antes).reverse(),
      cuenta = {};
    toca.forEach(h =>
      frenos(h.detail).forEach(f => {
        cuenta[f] = (cuenta[f] || 0) + 1;
      }),
    );
    const orden = Object.entries(cuenta).sort((a, b) => b[1] - a[1]);
    const freno = orden.length
      ? [
          el(
            'p',
            {},
            `En ${toca.length === 1 ? 'el único WOD tuyo' : `tus ${toca.length} WOD`} con alguno de estos movimientos en que lo apuntaste:`,
          ),
          el(
            'p',
            {},
            orden.map(([f, n]) => el('span', { class: 'freno' }, `${mayus(f)}${toca.length > 1 ? ` ${n}` : ''}`)),
          ),
        ]
      : [
          el(
            'p',
            { class: 'nota' },
            con.length ? 'Aún no lo has apuntado en ningún WOD con estos movimientos.' : 'Aún no consta en ningún WOD.',
          ),
        ];
    const parecidos = e.similar.length
      ? [
          el(
            'ul',
            { class: 'paridos' },
            e.similar.map(h => ficha(h, `Comparte el ${Math.round(h.overlap * 100)} % del trabajo.`)),
          ),
          el(
            'p',
            { class: 'nota' },
            e.pair ? 'Con esos ritmos, entre los dos saldría: ' : 'Solo con los parecidos saldría: ',
            el('b', {}, e.similar_estimate),
            '.',
          ),
        ]
      : el('p', { class: 'nota' }, 'No tienes ningún WOD que se parezca: la estimación es menos fiable.');
    pon(
      'w-parecidos',
      e.pair
        ? [
            el('h2', {}, 'Tus WOD por parejas'),
            pares.length
              ? el(
                  'ul',
                  { class: 'paridos' },
                  pares.slice(0, 4).map(h => ficha(h, '')),
                )
              : el('p', { class: 'nota' }, 'Aún no tienes ninguno a repartir: parto de un valor general.'),
            e.similar.length > 0 && [
              el('h3', { style: { 'margin-top': '20px' } }, 'Parecidos que hiciste tú solo'),
              parecidos,
            ],
          ]
        : [el('h2', {}, 'Tus WOD parecidos'), parecidos],
      el('h3', { style: { 'margin-top': '20px' } }, 'Qué te frenó antes'),
      freno,
      el(
        'p',
        { class: 'nota', style: { 'margin-top': '6px' } },
        `Lo apuntamos desde el 22/12 (${con.length} WOD hasta ahora).`,
      ),
    );
  }
  const tablaAciertos = (filas, hizo) =>
    el(
      'table',
      { style: { 'margin-top': '10px' } },
      el(
        'thead',
        {},
        el(
          'tr',
          {},
          ['Día', 'Estimado', hizo].map(t => el('th', { scope: 'col' }, t)),
        ),
      ),
      el(
        'tbody',
        {},
        filas
          .slice(0, 10)
          .map(r =>
            el(
              'tr',
              {},
              el('td', {}, dia(r.date)),
              el('td', {}, mayus(r.estimate || '–')),
              el('td', {}, mayus(r.result), r.hit ? '' : el('span', { class: 'nota' }, ' (fuera del rango)')),
            ),
          ),
      ),
    );
  function pintarAciertos() {
    const s = WOD.scoreboard(D.wh, D.wk.bt),
      duo = W().pair,
      pares = [...D.wk.pbt].reverse();
    const abierto = !!$('w-acierta').querySelector('details[open]');
    pon(
      'w-acierta',
      el(
        'details',
        { open: abierto },
        el('summary', {}, '¿Cuánto acierta?'),
        duo && [
          el(
            'p',
            {},
            'Por parejas parto de lo que tardarías tú solo y de cuánto os cundió en tus WOD a repartir. ',
            pares.length < 5 &&
              `Con solo ${D.wp.length}, el rango es ancho a propósito: cada uno que registres lo afina.`,
          ),
          el(
            'p',
            { class: 'nota' },
            'La cuenta se ajustó conociendo los del 31/10 y el 24/12: la prueba de verdad son los siguientes.',
          ),
          pares.length > 0 && tablaAciertos(pares, 'Hicisteis'),
          el('h3', { style: { 'margin-top': '20px' } }, 'Cuando vas solo'),
        ],
        s.n
          ? [
              el(
                'p',
                {},
                `En tus ${s.n} WOD con estimación se ha desviado un `,
                el('b', {}, `${s.mae_pct} %`),
                ` de media. En ${s.inside} acabaste dentro del rango.`,
              ),
              el(
                'p',
                { class: 'nota' },
                `Cada uno se estimó solo con los anteriores. No cuenta cómo llegas ese día: guardia, sueño o molestias.`,
              ),
              !duo && tablaAciertos(s.rows, 'Hiciste'),
            ]
          : el('p', {}, 'Hacen falta más WOD con resultado claro.'),
      ),
    );
  }
  /** Mientras no haya nada suyo en la pizarra, el ejemplo es siempre lo último que hizo. */
  function ejemplos() {
    const ultimo = [...D.wh, ...D.wp]
      .sort((a, b) => (a.date < b.date ? -1 : a.date > b.date ? 1 : a.order - b.order))
      .pop();
    if (ultimo && (S.wod.ejemplo ? S.wod.ejemplo.auto : !S.empezado)) ponerWod(ultimo, true);
    if (D.lh.length && (S.hal.ejemplo ? S.hal.ejemplo.auto : !S.empezado))
      ponerSesion(D.lh[D.lh.length - 1].date, true);
    S.empezado = true;
  }
  function todoWod() {
    avisar();
    pintarTablero();
    pintarWod();
    guardar();
    scrollTo({ top: 0, behavior: 'smooth' });
  }

  // ---------------------------------------------------------------- pestaña de halterofilia
  let halUi = [];
  const cambioHal = repinta => {
    S.hal.ejemplo = null;
    $('h-ejemplo').hidden = true;
    if (repinta) pintarTableroHal();
    pintarHal();
    guardar();
  };
  function pintarTableroHal() {
    const h = S.hal,
      r = h.rpe || sabeHal().usual,
      paso = d => {
        h.rpe = Math.min(LIFT.MAX_RPE, Math.max(6, r + d));
        cambioHal(true);
      };
    halUi = h.bloques.map((b, i) => {
      const info = el('span'),
        li = el(
          'li',
          { style: { 'grid-template-columns': '92px minmax(0,1fr) 40px' } },
          el('input', {
            style: { width: '92px' },
            value: b.scheme,
            placeholder: '3x3',
            'aria-label': `Series de ${b.name}`,
            autocomplete: 'off',
            oninput: ev => {
              b.scheme = ev.target.value;
              cambioHal();
            },
          }),
          el('button', { class: 'nom', onclick: () => elegirLev(i), 'aria-label': `Cambiar ${b.name}` }, b.name),
          el(
            'button',
            {
              class: 'x',
              'aria-label': `Quitar ${b.name}`,
              onclick: () => {
                h.bloques.splice(i, 1);
                cambioHal(true);
              },
            },
            '×',
          ),
          el(
            'div',
            { class: 'mas' },
            b.pct === ''
              ? el(
                  'button',
                  {
                    onclick: ev => {
                      b.pct = ' ';
                      pintarTableroHal();
                      $('h-tablero').querySelectorAll('.filas li')[i].querySelector('.kg input').focus();
                    },
                    'aria-label': `Poner porcentaje a ${b.name}`,
                  },
                  'Poner %',
                )
              : el(
                  'label',
                  { class: 'kg' },
                  'al',
                  el('input', {
                    style: { width: '46px' },
                    value: b.pct.trim(),
                    inputmode: 'decimal',
                    placeholder: '70',
                    'aria-label': `Porcentaje de ${b.name}, si lo pone la pizarra`,
                    autocomplete: 'off',
                    oninput: ev => {
                      b.pct = ev.target.value;
                      cambioHal();
                    },
                  }),
                  '%',
                ),
            info,
          ),
        );
      return { li, info };
    });
    const ej = h.ejemplo;
    $('h-ejemplo').hidden = !ej;
    if (ej)
      pon(
        'h-ejemplo',
        el('b', {}, `De ejemplo, tu sesión del ${dia(ej.date)}. `),
        `Acabaste con ${ej.results.join(', ').replace(/, ([^,]*)$/, ' y $1')} kg. Todo está calculado como si fuera ese día.`,
      );
    pon(
      'h-tablero',
      el(
        'div',
        { class: 'cab' },
        el('span', { style: { 'font-size': '24px' } }, `A RPE ${kgs(r)}`),
        el(
          'span',
          { style: { display: 'flex', gap: '6px' } },
          el('button', { onclick: () => paso(-0.5), disabled: r <= 6, 'aria-label': 'Bajar el esfuerzo' }, '−'),
          el(
            'button',
            { onclick: () => paso(0.5), disabled: r >= LIFT.MAX_RPE, 'aria-label': 'Subir el esfuerzo' },
            '+',
          ),
        ),
      ),
      el(
        'ul',
        { class: 'filas' },
        halUi.map(x => x.li),
      ),
      el(
        'div',
        { class: 'pie' },
        el('button', { onclick: () => elegirLev(null) }, 'Añadir bloque'),
        h.bloques.length > 0 &&
          el(
            'button',
            {
              class: 'liso',
              onclick: () => {
                S.hal = { ...S.hal, rpe: null, bloques: [], ejemplo: null };
                avisar();
                pintarTableroHal();
                pintarHal();
                guardar();
              },
            },
            'Borrar la pizarra',
          ),
      ),
    );
  }
  /** De qué single sale un porcentaje: el del movimiento o, en un complex, el que menos carga admite. */
  function refDe(b) {
    const n = b.complex ? b.base : b.key;
    return D.singles[n] ? n : D.singles[b.base] ? b.base : null;
  }

  function pintarHal() {
    const h = S.hal,
      sabe = sabeHal(),
      r = h.rpe || sabe.usual,
      e = h.bloques.length
        ? LIFT.estimate(
            { rpe: r, exercises: h.bloques.map(b => ({ name: b.name, scheme: b.scheme })) },
            sabe.history,
            h.ejemplo ? h.ejemplo.date : hoy(),
            sabe,
          )
        : { ok: false, why: 'Sube una captura o una foto de la pizarra, escríbela o añade los bloques.' };
    const by = {};
    if (e.ok)
      e.blocks.forEach(b => {
        by[b.row] = b;
      });
    halUi.forEach((x, i) => {
      const b = by[i],
        mal = b
          ? null
          : LIFT.liftOf(LIFT.parts(h.bloques[i].name))
            ? 'Faltan las series, por ejemplo 3x3'
            : 'No es halterofilia con barra';
      x.info.className = mal ? 'mal' : '';
      x.info.textContent =
        mal ||
        (b.first_time ? 'Primera vez: menos fiable' : b.prep ? 'Después viene más de lo mismo: algo más ligero' : '');
    });
    const vistas = !e.ok
      ? []
      : e.blocks.map(b => {
          const pct = dec(h.bloques[b.row].pct),
            ref = pct ? refDe(b) : null;
          return { b, pct, ref, kg: ref ? LIFT.r25((D.singles[ref].kg * pct) / 100) : b.estimate };
        });
    if (S.tab === 'halterofilia') {
      pon(
        'led',
        vistas.length
          ? el(
              'div',
              { style: { padding: '4px 0 12px' } },
              vistas.map(({ b, pct, ref, kg }) =>
                el(
                  'div',
                  { class: 'fila-led' },
                  el(
                    'p',
                    {},
                    mayus(b.key),
                    el('br'),
                    el(
                      'small',
                      {},
                      ref
                        ? `${b.scheme} al ${txt(pct)} % de tu ${ref}`
                        : `${b.scheme}, ${b.lighter ? 'la más pesada' : 'última serie'}. Entre ${b.low} y ${b.high} kg`,
                    ),
                  ),
                  el('p', {}, digito(g(kg).replace(',', '.'), `med${ref ? ' az' : ''}`), el('em', {}, 'kg')),
                ),
              ),
            )
          : [
              el('div', { class: 'cifras' }, el('div', { class: 'cifra' }, digito('--.-'))),
              el('p', { class: 'led-txt', style: { 'padding-bottom': '20px' } }, e.why),
            ],
      );
      $('fija').textContent = vistas.length
        ? vistas
            .map(v => `${mayus(v.b.key.length > 24 ? v.b.key.slice(0, 22) + '…' : v.b.key)} ${kgs(v.kg)} kg`)
            .join(' · ')
        : e.why;
    }
    const vistasFam = new Set();
    pon(
      'h-bloques',
      vistas.map(({ b, pct, ref, kg }, i) => {
        const fam = LIFT.family(b),
          abre = !vistasFam.has(fam);
        vistasFam.add(fam);
        const loads = ref ? b.all.slice(0, b.until).map(() => kg) : b.loads,
          cal = abre ? LIFT.warmup(b, loads[0], sabe.history, i === 0) : null,
          reps = b.all.slice(0, b.until),
          max = Math.max(...loads, 1);
        const col = (x, n, c) =>
          el(
            'div',
            { class: c },
            el('b', {}, kgs(x)),
            el('i', { style: { height: `${Math.max(3, (x / max) * 92)}px` } }),
            el('span', {}, n),
          );
        const otros = [6, 7, 8, 9].map(q => [q, LIFT.forecast(b, sabe.model, q, sabe.width).estimate]);
        return el(
          'article',
          { class: 'bloque' },
          el('h2', {}, `${mayus(b.key)} ${b.scheme}`),
          el(
            'div',
            { class: 'pasa' },
            el(
              'div',
              {
                class: 'cols',
                role: 'img',
                'aria-label': `${cal ? `Calentamiento: ${cal.loads.map(kgs).join(', ')} kg. ` : ''}Series: ${loads.map(kgs).join(', ')} kg`,
              },
              cal && cal.loads.map(x => col(x, cal.reps ? `×${g(cal.reps)}` : ' ', 'cal')),
              loads.map((x, j) => col(x, `×${reps[j]}`, 'ser')),
            ),
          ),
          el(
            'p',
            { class: 'nota', style: { 'margin-top': '8px' } },
            cal
              ? [
                  el('b', {}, 'En gris, el calentamiento'),
                  cal.from
                    ? `, repartido como el ${dia(cal.from.date)} (${cal.from.loads.map(kgs).join(', ')} antes de ${kgs(cal.from.first)} kg).`
                    : ', con un reparto general: no tienes ninguno apuntado.',
                ]
              : 'Sin calentamiento propio: ya vienes caliente del bloque anterior.',
            b.lighter
              ? ` Después, ${b.lighter === 1 ? 'una serie más ligera' : `${b.lighter} series más ligeras`}.`
              : '',
          ),
          ref
            ? el(
                'p',
                { style: { 'margin-top': '8px' } },
                `Tu mejor single de ${ref} es ${kgs(D.singles[ref].kg)} kg (${dia(D.singles[ref].date)}). Por tu historial, a RPE ${kgs(r)} acabarías con ${kgs(b.estimate)} kg.`,
              )
            : null,
          el('h3', { style: { 'margin-top': '16px' } }, 'Con cuánto acabarías a otro esfuerzo'),
          el(
            'div',
            { class: 'rpes' },
            otros.map(([q, x]) =>
              el(
                'button',
                {
                  'aria-pressed': String(q === r),
                  onclick: () => {
                    h.rpe = q;
                    cambioHal(true);
                  },
                },
                `RPE ${q}`,
                el('b', {}, `${kgs(x)} kg`),
              ),
            ),
          ),
          el('h3', { style: { 'margin-top': '16px' } }, 'Lo tuyo más parecido'),
          el(
            'ul',
            {},
            b.similar.map(s =>
              el(
                'li',
                {},
                el('b', {}, dia(s.date)),
                ` ${s.key === b.key ? '' : mayus(s.key) + ' '}${s.scheme}: ${s.result} kg${s.rpe ? `, RPE ${kgs(s.rpe)}` : ''}`,
              ),
            ),
          ),
        );
      }),
    );
    pintarPct();
    pintarAciertosHal();
  }
  function pintarPct() {
    const lista = Object.entries(D.singles)
      .filter(([n]) => n !== 'front squat')
      .sort((a, b) => b[1].kg - a[1].kg);
    if (!lista.length) return pon('h-pct');
    const pide = S.hal.bloques.map(b => LIFT.liftOf(LIFT.parts(b.name))).filter(Boolean)[0],
      ref = D.singles[S.hal.ref] ? S.hal.ref : (pide && refDe(pide)) || lista[0][0],
      x = D.singles[ref];
    pon(
      'h-pct',
      el('h2', {}, 'Porcentajes de tu mejor single'),
      el(
        'select',
        {
          'aria-label': 'Levantamiento',
          style: { 'max-width': '100%' },
          onchange: ev => {
            S.hal.ref = ev.target.value;
            pintarPct();
            guardar();
          },
        },
        lista.map(([n, s]) => el('option', { value: n, selected: n === ref }, `${mayus(n)}, ${kgs(s.kg)} kg`)),
      ),
      el(
        'div',
        { class: 'pct' },
        [50, 55, 60, 65, 70, 75, 80, 85, 90, 95, 100, 105].map(p =>
          el('p', {}, el('span', {}, `${p} %`), el('b', {}, kgs(LIFT.r25((x.kg * p) / 100)))),
        ),
      ),
      el(
        'p',
        { class: 'nota', style: { 'margin-top': '8px' } },
        `En kg, de 2,5 en 2,5. ${kgs(x.kg)} kg el ${dia(x.date)}${x.how === 'complex' ? ', dentro de un complex' : ''}. El push press no sale porque no consta ningún single.`.replace(
          D.singles['push press'] ? / El push press.*$/ : /$^/,
          '',
        ),
      ),
    );
  }
  function pintarAciertosHal() {
    const s = LIFT.scoreboard(D.lh, D.lk.bt);
    const abierto = !!$('h-acierta').querySelector('details[open]');
    pon(
      'h-acierta',
      el(
        'details',
        { open: abierto },
        el('summary', {}, '¿Cuánto acierta?'),
        s.n
          ? [
              el(
                'p',
                {},
                `En tus ${s.n} bloques con estimación se ha desviado un `,
                el('b', {}, `${s.mae_pct} %`),
                ` de media, unos ${s.mae_kg} kg. En ${s.inside} acabaste dentro del rango.`,
              ),
              s.new.n > 0 &&
                el('p', {}, `La primera vez que haces un movimiento o un complex falla más: un ${s.new.mae_pct} %.`),
              el(
                'p',
                { class: 'nota' },
                'Dice con cuánto acabas a tu esfuerzo habitual, no tu máximo. No cuenta cómo llegas ese día: guardia, sueño o molestias.',
              ),
              el(
                'table',
                { style: { 'margin-top': '10px' } },
                el(
                  'thead',
                  {},
                  el(
                    'tr',
                    {},
                    ['Día', 'Bloque', 'Estimado', 'Hiciste'].map(t => el('th', { scope: 'col' }, t)),
                  ),
                ),
                el(
                  'tbody',
                  {},
                  s.rows
                    .slice(0, 10)
                    .map(r =>
                      el(
                        'tr',
                        {},
                        el('td', {}, dia(r.date)),
                        el('td', {}, `${mayus(r.key)} ${r.scheme}`),
                        el('td', {}, kgs(r.estimate)),
                        el('td', {}, r.result, r.hit ? '' : el('span', { class: 'nota' }, ' (fuera)')),
                      ),
                    ),
                ),
              ),
            ]
          : el('p', {}, 'Hacen falta más sesiones con cargas.'),
      ),
    );
  }

  // ---------------------------------------------------------------- elegir movimientos
  function elegirMov(i) {
    const w = W(),
      caja = $('d-elegir-c'),
      poner = (key, name, sec) => {
        const u = D.usos[key] || {},
          viejo = i === null ? null : w.items[i],
          unit = MIDE[key] ? (viejo && MIDE[key].includes(viejo.unit) ? viejo.unit : MIDE[key][0]) : 'reps',
          kg = u.kg || (REF[key] ? REF[key] / (key === 'db_deadlift' ? 2 : 1) : null);
        const x = {
          key: key || null,
          name: name || NOMBRE[key],
          qty: viejo ? viejo.qty : w.format === 'series' ? '' : txt(u.reps || (unit === 'm' ? 200 : 10)),
          unit,
          kg: viejo && !viejo.key && dec(viejo.kg) && REF[key] ? viejo.kg : txt(kg),
          imp: key === 'db_deadlift' ? 2 : 1,
          sec: sec || null,
        };
        if (i === null) w.items.push(x);
        else w.items[i] = x;
        $('d-elegir').close();
        cambioWod(true);
      };
    const boton = k =>
      el('button', { onclick: () => poner(k) }, NOMBRE[k], D.usos[k] ? el('small', {}, `${D.usos[k].n}`) : null);
    const mios = Object.entries(D.usos)
        .filter(([k]) => NOMBRE[k])
        .sort((a, b) => b[1].n - a[1].n)
        .slice(0, 10)
        .map(x => x[0]),
      lista = el('div');
    const pinta = q => {
      const f = WOD.plain(q),
        va = k => !f || WOD.plain(`${NOMBRE[k]} ${WOD.NAMES[k]}`).includes(f),
        otro = WOD.movement(q);
      pon(
        lista,
        !f && [el('h3', {}, 'Los que más haces, y en cuántos WOD'), el('div', { class: 'fichas' }, mios.map(boton))],
        GRUPOS.map(([t, ks]) => {
          const v = ks.filter(k => va(k) || (otro && otro[0] === k));
          return v.length ? [el('h3', {}, t), el('div', { class: 'fichas' }, v.map(boton))] : null;
        }),
        f && [
          el('h3', {}, 'No está en la lista'),
          el('p', { class: 'nota' }, 'Úsalo con sus segundos por repetición. Sin datos tuyos será menos fiable.'),
          el(
            'div',
            { class: 'marca' },
            el('input', { id: 'e-sec', value: '3', inputmode: 'decimal', 'aria-label': 'Segundos por repetición' }),
            'segundos',
            el(
              'button',
              {
                onclick: () => {
                  const s = dec($('e-sec').value);
                  if (s) poner(null, q.trim().slice(0, 40), s);
                },
              },
              `Usar «${q.trim().slice(0, 24)}»`,
            ),
          ),
        ],
      );
    };
    pon('d-elegir-t', i === null ? 'Añadir movimiento' : 'Cambiar movimiento');
    pon(
      caja,
      el('input', {
        type: 'search',
        placeholder: 'Buscar',
        'aria-label': 'Buscar movimiento',
        autocomplete: 'off',
        oninput: ev => pinta(ev.target.value),
      }),
      el('div', { style: { height: '14px' } }),
      lista,
    );
    pinta('');
    $('d-elegir').showModal();
  }
  function elegirLev(i) {
    const cuenta = {},
      piezas = [];
    D.lh.forEach(h => {
      cuenta[h.key] = (cuenta[h.key] || 0) + 1;
    });
    const poner = name => {
      if (i === null) S.hal.bloques.push({ name, scheme: '3x3', pct: '' });
      else S.hal.bloques[i].name = name;
      $('d-elegir').close();
      cambioHal(true);
    };
    const hecho = el('div', { class: 'hecho' }),
      texto = () => piezas.map(([n, k]) => (n > 1 ? `${n} ${k}` : k)).join(' + '),
      pinta = () =>
        pon(
          hecho,
          piezas.length
            ? [
                el('span', {}, texto()),
                el('button', { class: 'fuerte', onclick: () => poner(texto()) }, 'Usar'),
                el(
                  'button',
                  {
                    class: 'liso',
                    onclick: () => {
                      piezas.pop();
                      pinta();
                    },
                  },
                  'Quitar el último',
                ),
              ]
            : el('span', { class: 'nota' }, 'Toca los movimientos en orden; dos veces, si se repite.'),
        );
    pon('d-elegir-t', i === null ? 'Añadir bloque' : 'Cambiar bloque');
    pon(
      'd-elegir-c',
      el('h3', {}, 'Los tuyos'),
      el(
        'div',
        { class: 'fichas' },
        Object.entries(cuenta)
          .sort((a, b) => b[1] - a[1])
          .map(([k, n]) => el('button', { onclick: () => poner(k) }, k, el('small', {}, String(n)))),
      ),
      el('h3', {}, 'Montar uno, suelto o complex'),
      hecho,
      el(
        'div',
        { class: 'fichas' },
        [...LIFT.LIFTS.map(l => l[0]), '3-position squat snatch', '3-position squat clean'].map(k =>
          el(
            'button',
            {
              onclick: () => {
                if (k.includes('position')) return poner(k);
                const u = piezas[piezas.length - 1];
                if (u && u[1] === k) u[0]++;
                else piezas.push([1, k]);
                pinta();
              },
            },
            k,
          ),
        ),
      ),
    );
    pinta();
    $('d-elegir').showModal();
  }

  // ---------------------------------------------------------------- foto y texto
  function avisar(...x) {
    const k = x.flat(2).filter(Boolean);
    $('aviso').hidden = !k.length;
    pon('aviso', k);
  }
  const CULPA = {
    not_granted: 'No has dado permiso para usar Claude aquí. Puedes escribirla o tocar los movimientos.',
    rate_limited: 'Claude está al límite de uso. Prueba más tarde o escríbela.',
    image_rejected: 'No he podido abrir esa imagen. Prueba con otra, en JPG o PNG.',
    refused: 'Claude no ha querido leer esa imagen. Prueba con otra.',
    invalid_json: 'No he entendido la respuesta. Prueba otra vez.',
    session_expired: 'Tu sesión ha caducado: vuelve a entrar en Claude.',
    images_unavailable: 'Aquí no se pueden mandar fotos. Abre la calculadora en la app de Claude o escríbela.',
  };
  async function conClaude(texto, fotos) {
    if (!sample)
      return avisar(
        el(
          'p',
          {},
          'Leer con Claude solo funciona dentro de la app o la web de Claude. Puedes escribir la pizarra o tocar los movimientos.',
        ),
      );
    parar = new AbortController();
    avisar(
      el('p', {}, el('b', {}, 'Claude está leyendo la pizarra. '), 'Suele tardar entre 10 y 60 segundos.'),
      el('button', { onclick: () => parar.abort() }, 'Parar'),
    );
    $('b-foto').disabled = $('b-texto').disabled = true;
    try {
      const j = await sample.json(LEER.instrucciones(texto, fotos && fotos.length), {
        signal: parar.signal,
        ...(fotos ? { images: fotos } : {}),
      });
      volcar(LEER.deClaude(j));
    } catch (e) {
      if (e && e.code === 'cancelled') avisar();
      else avisar(el('p', {}, CULPA[e && e.code] || 'No he podido leerla ahora. Prueba otra vez o escríbela.'));
    } finally {
      $('b-foto').disabled = $('b-texto').disabled = false;
    }
  }
  /** Pone en la pizarra lo leído, venga de Claude o del texto, y enseña las dudas. */
  function volcar(r) {
    if (r.w) S.wod = { versiones: [{ nombre: 'Rx', w: r.w }], activa: 0, meta: null, ejemplo: null };
    if (r.hal)
      S.hal = {
        ...S.hal,
        rpe: r.hal.rpe ? Math.min(9, Math.max(6, r.hal.rpe)) : null,
        bloques: r.hal.blocks,
        ejemplo: null,
      };
    pintarTablero();
    pintarTableroHal();
    pintarWod();
    pintarHal();
    guardar();
    if (r.w && !r.hal) ir('wod');
    else if (r.hal && !r.w) ir('halterofilia');
    const lista = (t, a) =>
        a.length > 0 &&
        el(
          'div',
          {},
          el('b', {}, t),
          el(
            'ul',
            {},
            a.map(x => el('li', {}, x)),
          ),
        ),
      otra = r.w && r.hal;
    avisar(
      r.w || r.hal
        ? el(
            'p',
            {},
            el('b', {}, otra ? 'Leídos el WOD y la halterofilia, cada uno en su pestaña. ' : 'Leída. '),
            'Repasa las repeticiones y los kilos.',
          )
        : r.no
          ? null
          : el('p', {}, 'No he encontrado un WOD ni halterofilia que pueda estimar.'),
      r.no &&
        el(
          'p',
          {},
          el('b', {}, 'Ese WOD no lo puedo estimar: '),
          r.no.replace(/\.$/, ''),
          '. El método vale para WOD seguidos, tú solo o por parejas a repartir.',
        ),
      lista('Dudas', r.dudas || []),
      lista('No lo estimo', r.otras || []),
    );
  }
  function abrirTexto() {
    const hal = S.tab === 'halterofilia';
    $('d-texto-n').textContent = hal
      ? 'Un bloque por línea: movimiento y series. Por ejemplo: power clean 3x3'
      : 'Por ejemplo: AMRAP 12: 14 DB hang clean + S2OH 22,5 kg, 12 C2B, 10 burpees';
    $('d-texto-e').textContent = '';
    $('d-texto-claude').hidden = !sample;
    $('d-texto').showModal();
    $('d-texto-v').focus();
  }
  function leerTexto() {
    const t = $('d-texto-v').value,
      mal = m => {
        $('d-texto-e').textContent = m;
      };
    if (!t.trim()) return mal('Escribe algo primero.');
    const r = LEER.leer(t, S.tab),
      claude = sample ? ' Prueba con «Que lo lea Claude».' : '';
    if (!r.w && !r.hal)
      return mal(
        r.no
          ? `Ese WOD ${r.no}: el método no vale para él.`
          : `${r.dudas.find(x => /^No reconozco/.test(x)) || 'No reconozco ningún movimiento.'}${claude}`,
      );
    $('d-texto').close();
    volcar(r);
  }
  /** iPhone puede dar HEIC: si no es un tipo que Claude acepte, se pasa a JPG aquí mismo. */
  async function fotoLista(f) {
    if (/^image\/(jpeg|png|webp|gif)$/.test(f.type) && f.size < 15e6) return f;
    const url = URL.createObjectURL(f);
    try {
      const im = await new Promise((ok, no) => {
          const x = new Image();
          x.onload = () => ok(x);
          x.onerror = no;
          x.src = url;
        }),
        k = Math.min(1, 2000 / Math.max(im.naturalWidth, im.naturalHeight)),
        c = el('canvas');
      c.width = im.naturalWidth * k;
      c.height = im.naturalHeight * k;
      c.getContext('2d').drawImage(im, 0, 0, c.width, c.height);
      return await new Promise((ok, no) => c.toBlob(b => (b ? ok(b) : no()), 'image/jpeg', 0.88));
    } finally {
      URL.revokeObjectURL(url);
    }
  }

  // ---------------------------------------------------------------- hoja de registro
  const COPIA = { fecha: '' };
  function estado(t, boton) {
    pon(
      'estado',
      t,
      boton && [
        el('br'),
        el(
          'button',
          { class: 'liso', style: { 'min-height': '32px', padding: '2px 0', color: '#fff' }, onclick: boton[1] },
          boton[0],
        ),
      ],
    );
  }
  const resumen = () =>
    `${D.wh.length} WOD${D.wp.length ? `, ${D.wp.length} por parejas` : ''} y ${D.lh.length} bloques tuyos`;
  function aFilas(v) {
    const i = v.findIndex(r => Array.isArray(r) && r.includes('Detalle JSON')),
      cab =
        i < 0
          ? ['Fecha', 'ID actividad', 'Actividad', 'RPE', 'Sensaciones', 'Notas', 'Registrado', 'Detalle JSON']
          : v[i];
    return v
      .slice(i + 1)
      .filter(Array.isArray)
      .map(r =>
        Object.fromEntries(
          ['Fecha', 'ID actividad', 'Actividad', 'Notas', 'Detalle JSON'].map(k => [k, r[cab.indexOf(k)] || '']),
        ),
      );
  }
  function recibir(values, cuando) {
    if (!Array.isArray(values)) return false;
    const f = aFilas(values);
    if (!WOD.loadHistory(f).length) return false;
    usar(f);
    if (S.wod.versiones.length === 1 && !ocupado()) ejemplos();
    leida = cuando;
    reintento = false;
    const d = new Date(cuando),
      hoyMismo = d.toDateString() === new Date().toDateString();
    estado(
      `${resumen()}. Hoja leída ${hoyMismo ? 'a las' : `el ${d.getDate()}/${d.getMonth() + 1} a las`} ${d.getHours()}:${String(d.getMinutes()).padStart(2, '0')}`,
    );
    repintar();
    return true;
  }
  /** Las filas, vengan ya abiertas o como texto JSON. */
  function valores(r) {
    const abre = x => {
      if (typeof x === 'string')
        try {
          x = JSON.parse(x);
        } catch (e) {
          return null;
        }
      return (
        x &&
        (x.values || (x.result && x.result.values) || (x.valueRanges && x.valueRanges[0] && x.valueRanges[0].values))
      );
    };
    for (const x of r
      ? [r.payload, r.structuredContent, ...(Array.isArray(r.content) ? r.content.map(b => b && b.text) : [])]
      : []) {
      const v = abre(x);
      if (Array.isArray(v)) return v;
    }
    return null;
  }
  const PORQUE = {
    needs_reauth: 'Vuelve a conectar Google Sheets en Claude',
    server_not_connected: 'Conecta Google Sheets en Claude',
    server_not_found: 'Conecta Google Sheets en Claude',
    selection_required: 'Elige qué cuenta de Google Sheets usar',
    blocked_by_policy: 'Tu cuenta no deja leer la hoja desde aquí',
    not_granted: 'Falta tu permiso para leer la hoja',
    not_in_manifest: 'Falta tu permiso para leer la hoja',
    approval_required: 'Falta tu permiso para leer la hoja',
    consent_required: 'Falta tu permiso para leer la hoja',
  };
  /** Hay algo a medias en la página: no se le cambia la pizarra debajo del dedo. */
  const ocupado = () => {
    const f = document.activeElement;
    return (
      !!document.querySelector('dialog[open]') ||
      !!(f && f.closest && f.closest('.tablero') && /INPUT|SELECT/.test(f.tagName))
    );
  };
  /** Si la hoja no cabe en una respuesta, por tramos de filas, cada vez más cortos. */
  async function porTrozos() {
    const todo = [];
    for (let a = 1, n = 60; a < 6000;) {
      let v;
      try {
        v =
          valores(
            await mcp.callTool(HOJA.servidor, HOJA.tool, { spreadsheetId: HOJA.id, range: `RPE!A${a}:H${a + n - 1}` }),
          ) || [];
      } catch (e) {
        if (e && e.code === 'response_too_large' && n > 4) {
          n = Math.ceil(n / 2);
          continue;
        }
        throw e;
      }
      if (!v.length) break;
      while (v.length < n) v.push([]); // Google no manda las filas vacías del final
      todo.push(...v);
      a += n;
    }
    return recibir(todo, Date.now());
  }
  function fallo(e) {
    const c = e && e.code;
    if (c === 'response_too_large' && !(e && e.trozos))
      return porTrozos().then(
        ok => {
          if (!ok) fallo({});
        },
        x => fallo({ code: x && x.code, trozos: true }),
      );
    if (c === 'bad_request' && !directa) {
      directa = true;
      return leerHoja();
    } // si no se puede seguir la hoja, al menos leerla una vez
    if (e && e.retryable && !reintento) {
      reintento = true;
      setTimeout(leerHoja, Math.min(60000, e.retryAfterMs || 3000 + Math.random() * 2000));
    }
    estado(
      `${PORQUE[c] || 'No he podido leer la hoja'}. ${leida ? 'Sigo con lo último leído' : `Uso la copia del ${COPIA.fecha}`}.`,
      ['Leer mi hoja', leerHoja],
    );
  }
  async function leerHoja() {
    estado('Leyendo tu hoja');
    try {
      const r = await mcp.callTool(
        HOJA.servidor,
        HOJA.tool,
        { spreadsheetId: HOJA.id, range: HOJA.rango },
        { cache: { staleTime: 0, gcTime: 6048e5, refresh: true } },
      );
      if (!recibir(valores(r), Date.now())) fallo({});
    } catch (e) {
      fallo(e);
    }
  }
  async function conectar() {
    const use = n => {
      try {
        return Promise.resolve(window.claude && window.claude.use ? window.claude.use(n) : null).catch(() => null);
      } catch (e) {
        return Promise.resolve(null);
      }
    };
    use('sample').then(async s => {
      sample = s;
      if (!s) return;
      const l = await s.limits().catch(() => null);
      if (l && !l.images) $('b-foto').hidden = true;
      else if (l) maxFotos = Math.min(maxFotos, l.images.maxCount || 1);
    });
    mcp = await use('mcp');
    if (!mcp) return estado(`${resumen()}, copia del ${COPIA.fecha}. Ábrela en Claude para leer tu hoja`);
    if (!leida) estado('Leyendo tu hoja');
    mcp.watchTool(
      HOJA.servidor,
      HOJA.tool,
      { spreadsheetId: HOJA.id, range: HOJA.rango },
      ev => {
        if (ev.type === 'error') return fallo(ev.error);
        if (!recibir(valores(ev.result), ev.result.cache ? ev.result.cache.storedAt : Date.now())) fallo({});
      },
      { cache: { staleTime: 60000, gcTime: 6048e5 } },
    );
  }

  // ---------------------------------------------------------------- arranque
  function repintar() {
    if (!ocupado()) {
      pintarTablero();
      pintarTableroHal();
    }
    pintarWod();
    pintarHal();
  }
  function ir(tab, sinHash) {
    S.tab = tab;
    for (const t of ['wod', 'halterofilia']) {
      $(t).hidden = t !== tab;
      $('t-' + t).setAttribute('aria-selected', String(t === tab));
    }
    if (!sinHash && location.hash !== '#' + tab) history.replaceState(null, '', '#' + tab);
    if (D) {
      if (tab === 'wod') pintarWod();
      else pintarHal();
      guardar();
    }
  }
  async function arrancar(previo) {
    let guardado = previo && previo.wod ? previo : null;
    if (!guardado)
      try {
        guardado = JSON.parse(localStorage.getItem('calculadora-v1'));
      } catch (e) {
        guardado = null;
      }
    const c = await fetch('datos.json').then(r => r.json());
    COPIA.fecha = dia(c.leida);
    usar(c.datos);
    if (
      guardado &&
      guardado.wod &&
      Array.isArray(guardado.wod.versiones) &&
      guardado.wod.versiones.length &&
      guardado.hal
    )
      S = guardado;
    if (S.wod.versiones.length === 1) ejemplos();
    estado(`${resumen()}, copia del ${COPIA.fecha}`);
    ir(['wod', 'halterofilia'].includes(location.hash.slice(1)) ? location.hash.slice(1) : S.tab || 'wod');
    pintarTablero();
    pintarTableroHal();
    pintarWod();
    pintarHal();
    conectar();
  }
  $('t-wod').addEventListener('click', ev => {
    ev.preventDefault();
    ir('wod');
  });
  $('t-halterofilia').addEventListener('click', ev => {
    ev.preventDefault();
    ir('halterofilia');
  });
  addEventListener('hashchange', () => {
    const h = location.hash.slice(1);
    if (['wod', 'halterofilia'].includes(h) && h !== S.tab) ir(h, true);
  });
  $('b-foto').addEventListener('click', () => $('f-foto').click());
  $('f-foto').addEventListener('change', async ev => {
    const f = [...ev.target.files].slice(0, maxFotos);
    ev.target.value = '';
    if (!f.length) return;
    try {
      conClaude(null, await Promise.all(f.map(fotoLista)));
    } catch (e) {
      avisar(el('p', {}, CULPA.image_rejected));
    }
  });
  $('b-texto').addEventListener('click', abrirTexto);
  $('d-texto-ok').addEventListener('click', leerTexto);
  $('d-texto-claude').addEventListener('click', () => {
    const t = $('d-texto-v').value;
    if (!t.trim()) {
      $('d-texto-e').textContent = 'Escribe algo primero.';
      return;
    }
    $('d-texto').close();
    conClaude(t, null);
  });
  document
    .querySelectorAll('[data-cerrar]')
    .forEach(b => b.addEventListener('click', () => b.closest('dialog').close()));
  document.querySelectorAll('dialog').forEach(d =>
    d.addEventListener('click', ev => {
      if (ev.target === d) d.close();
    }),
  );
  new IntersectionObserver(([x]) => $('fija').classList.toggle('ver', !x.isIntersecting)).observe($('led'));
  const hot = window.claude && window.claude.hot;
  if (hot && hot.snapshot) hot.snapshot(() => S);
  const inicio = d => arrancar(d || {}).catch(() => estado('No he podido cargar tus datos. Vuelve a abrir la página'));
  if (hot && hot.ready) hot.ready(inicio);
  else inicio(hot && hot.data);
})();
