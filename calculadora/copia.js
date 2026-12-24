/* Rehace datos.json, la copia de seguridad de la calculadora: lo que usa si no puede leer la hoja.
   Solo lleva las filas que cuentan y deja fuera notas, sensaciones y pulsaciones, que no intervienen en el cálculo.
   Uso: node calculadora/copia.js [training_feedback.json] [datos.json] */
const fs = require('fs');
const path = require('path');
require('./wod.js');
require('./halterofilia.js');

const [de = path.join(__dirname, '..', 'training_feedback.json'), a = path.join(__dirname, 'datos.json')] =
  process.argv.slice(2);
const FUERA =
  /^(notes?|reps_note|rpe_note|rpe_scope|sensations|pre_training_sensations|pain.*|dolor.*|reason|stop_reason|garmin_.*|hr_estimate|.*bpm.*|recording|context|dictated_.*|milestones?|segment|.*volume.*)$/;
const poda = o => {
  if (Array.isArray(o)) return o.map(poda);
  if (!o || typeof o !== 'object') return o;
  return Object.fromEntries(
    Object.entries(o)
      .filter(([k]) => !FUERA.test(k))
      .map(([k, v]) => [k, poda(v)]),
  );
};

/** Todo lo que la página saca de unas filas, para comprobar que la poda no cambia nada. */
function resumen(filas) {
  const wh = WOD.loadHistory(filas);
  const wp = WOD.loadHistory(filas, null, true);
  const lh = LIFT.loadHistory(filas);
  const wk = WOD.learn(wh, wp);
  const lk = LIFT.learn(lh, '2027-01-01');
  const todo = {
    wh,
    wp,
    lh,
    wods: WOD.scoreboard(wh, wk.bt),
    parejas: wk.pbt,
    bloques: LIFT.scoreboard(lh, lk.bt),
    singles: LIFT.bestSingles(filas),
    modelos: [wk.model, lk.model],
    calienta: lh.map(b => LIFT.warmup({ ...b, all: [b.reps], loads: b.loads }, b.loads[0], lh, true)),
  };
  // el orden de fila y el detalle en bruto cambian al podar; los decimales, en la cifra 15
  return JSON.stringify(todo, (k, v) => {
    if (['order', 'src', 'detail', 'row'].includes(k)) return undefined;
    return typeof v === 'number' ? Number(v.toPrecision(10)) : v;
  });
}

const hoja = JSON.parse(fs.readFileSync(de, 'utf8')).source_rows_AH;
const cuenta = r =>
  WOD.loadHistory([r]).length ||
  WOD.loadHistory([r], null, true).length ||
  LIFT.loadHistory([r]).length ||
  Object.keys(LIFT.bestSingles([r])).length;
const datos = hoja
  .filter(r => r['Detalle JSON'] && cuenta(r))
  .map(r => ({
    Fecha: r.Fecha,
    'ID actividad': r['ID actividad'],
    Actividad: r.Actividad,
    'Detalle JSON': poda(JSON.parse(r['Detalle JSON'])),
  }));
if (resumen(datos) !== resumen(hoja)) throw new Error('La copia no da lo mismo que la hoja: revisa FUERA en copia.js');
fs.writeFileSync(a, JSON.stringify({ leida: new Date().toISOString(), filas: hoja.length, datos }));
console.log(`${datos.length} filas de ${hoja.length}, ${Math.round(fs.statSync(a).size / 1024)} KB`);
