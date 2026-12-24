/* Pasa por la página los mismos datos que el test pasa por Python. Entra y sale JSON; no calcula nada propio.
   Uso: node comparar.js [carpeta con wod.js y halterofilia.js] < {"filas", "wods", "sesiones", "hoy"} */
const path = require('path');
const dir = path.resolve(process.argv[2] || __dirname);
require(path.join(dir, 'wod.js'));
require(path.join(dir, 'halterofilia.js'));

const { filas, wods, sesiones, hoy } = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const pick = (o, claves) => Object.fromEntries(claves.map(k => [k, o[k] === undefined ? null : o[k]]));
const de = (o, claves) => claves.map(k => o[k]);

const wh = WOD.loadHistory(filas);
const wp = WOD.loadHistory(filas, null, true);
const lh = LIFT.loadHistory(filas);
const wk = WOD.learn(wh, wp);
const lk = LIFT.learn(lh, hoy);
const mw = WOD.scoreboard(wh, wk.bt);
const ml = LIFT.scoreboard(lh, lk.bt);
const hechos = a => a.map(h => de(h, ['date', 'seconds', 'kind', 'result', 'work']));
const filasWod = a =>
  a.map(x =>
    pick(x, ['date', 'title', 'activity_id', 'kind', 'result', 'estimate', 'range', 'faster_pct', 'hit', 'rpe']),
  );

process.stdout.write(
  JSON.stringify({
    wod_historial: hechos(wh),
    parejas_historial: hechos(wp),
    wod_filas: filasWod(mw.rows),
    wod_marcador: pick(mw, ['n', 'mae_pct', 'similar_mae_pct', 'inside', 'clean']),
    hal_filas: ml.rows.map(x =>
      pick(x, [
        ...['date', 'key', 'scheme', 'estimate', 'low', 'high', 'result', 'diff_pct', 'hit', 'seen', 'rpe'],
        'usual_rpe',
      ]),
    ),
    hal_marcador: pick(ml, [
      ...['n', 'mae_pct', 'mae_kg', 'inside', 'known_mae_pct', 'new', 'repeat', 'clean', 'sessions', 'blocks'],
    ]),
    wods: wods.map(d => {
      const e = WOD.estimate(d, wh, wk);
      if (!e.ok) return { ok: false, why: e.why };
      return {
        ok: true,
        ...pick(e, ['estimate', 'range', 'round_seconds', 'similar_estimate', 'lines', 'no_history']),
        similar: e.similar.map(s => [s.date, s.title, s.result, s.rpe, Number(s.overlap.toFixed(2))]),
        pair: e.pair && { factor: e.pair.factor, n: e.pair.n, rows: filasWod(e.pair.rows) },
      };
    }),
    sesiones: sesiones.map(d => {
      const e = LIFT.estimate(d, lh, hoy, lk);
      if (!e.ok) return { ok: false, why: e.why };
      return {
        ok: true,
        ...pick(e, ['rpe', 'unknown']),
        blocks: e.blocks.map(b => ({
          ...pick(b, ['key', 'scheme', 'estimate', 'low', 'high', 'loads', 'lighter', 'first_time', 'prep']),
          similar: b.similar.map(h => de(h, ['date', 'key', 'scheme', 'result', 'rpe'])),
        })),
      };
    }),
  }),
);
