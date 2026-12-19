/**
 * Garmin Recovery V9.26 — HojaApp.gs (19-12-2026; V9.24 + pestaña «Panel»).
 *
 * Puente para la página de registro de Claude. Una página de Claude solo puede
 * leer y escribir tu hoja de Google; no puede descargar nada de GitHub. Este
 * archivo copia en la hoja lo que la página necesita saber:
 *
 * - Pestaña «Actividades»: tus actividades de los últimos 21 días (ID de
 *   Intervals, fecha, hora, minutos, tipo, FC), para emparejar cada entreno con
 *   su ID exacto como se hace en el chat.
 * - Pestaña «Hoy»: la decisión del día (zona, RPE máximo, volumen, pauta) y el
 *   turno de hoy y de mañana.
 * - Pestaña «Panel» (V9.26): el resumen de progreso y análisis que prepara GitHub
 *   (app/panel_claude.json), partido en trozos de 40.000 caracteres.
 * - Pestaña «Registros»: la crea vacía si no existe. Ahí guarda la página las
 *   encuestas de sensaciones, pesos y descansos; GitHub las importa a los JSON
 *   del repositorio (secreto REGISTROS_CSV_URL). Este archivo nunca la modifica.
 *
 * Lee solo archivos públicos del repositorio (raw.githubusercontent.com). No usa
 * GITHUB_TOKEN ni GARMIN_ORIGIN_KEY_V291, no lanza Syncs y no toca los demás
 * activadores. Nunca escribe en las pestañas RPE, Planificados, Pendientes, Peso ni Registros.
 *
 * Instalación: pegar este archivo, añadir el permiso de hojas de cálculo en
 * appsscript.json y ejecutar UNA VEZ instalarHojaApp().
 */
const HOJA_APP = Object.freeze({
  sheetId: '1vbxls-yyBOs8_gAmp9ld2WI_Ss9jvXNMFbxV5TKWX_k',
  raw: 'https://raw.githubusercontent.com/CarpetoX/garmin-recovery/main/',
  days: 21,
  everyMinutes: 15,
  zone: 'Europe/Madrid',
  handler: 'actualizarHojaApp',
  tabs: {
    actividades: ['ID actividad', 'Fecha', 'Inicio', 'Minutos', 'Tipo', 'Nombre', 'FC media', 'FC máx', 'Carga'],
    hoy: ['Clave', 'Valor'],
    panel: ['Parte', 'JSON'],
    registros: ['ID registro', 'Fecha', 'Hora', 'Tipo', 'Datos JSON', 'Registrado']
  }
});

function hojaAppLeerJson_(path) {
  const url = HOJA_APP.raw + path + '?t=' + Date.now();
  const res = UrlFetchApp.fetch(url, { muteHttpExceptions: true, headers: { 'Cache-Control': 'no-cache' } });
  if (res.getResponseCode() !== 200) throw new Error(path + ': HTTP ' + res.getResponseCode());
  return JSON.parse(res.getContentText('UTF-8'));
}

function hojaAppPestana_(ss, name, header) {
  let sh = ss.getSheetByName(name);
  if (!sh) {
    sh = ss.insertSheet(name);
    sh.getRange(1, 1, 1, header.length).setValues([header]).setFontWeight('bold');
    sh.setFrozenRows(1);
  }
  return sh;
}

/** Sustituye el contenido bajo la cabecera (solo en pestañas que gestiona este archivo). */
function hojaAppEscribir_(sh, header, rows) {
  sh.getRange(1, 1, 1, header.length).setValues([header]);
  const last = sh.getLastRow();
  if (last > 1) sh.getRange(2, 1, last - 1, Math.max(sh.getLastColumn(), header.length)).clearContent();
  if (rows.length) sh.getRange(2, 1, rows.length, header.length).setValues(rows);
}

function hojaAppFecha_(d) {
  return Utilities.formatDate(d, HOJA_APP.zone, 'yyyy-MM-dd');
}

function hojaAppTurno_(cal, day) {
  const days = (cal && cal.days) || {};
  if (days[day]) return days[day];
  const month = day.slice(0, 7);
  return (cal && (cal.confirmed_months || []).indexOf(month) >= 0) ? 'libre' : 'sin dato';
}

/** Activador cada 15 min. Nunca lanza errores hacia fuera: los apunta en «Hoy». */
function actualizarHojaApp() {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(20000)) return { skipped: 'locked' };
  const ss = SpreadsheetApp.openById(HOJA_APP.sheetId);
  const out = { actividades: 0, errores: [] };
  try {
    hojaAppPestana_(ss, 'Registros', HOJA_APP.tabs.registros);  // nunca se borra ni se reescribe

    const shA = hojaAppPestana_(ss, 'Actividades', HOJA_APP.tabs.actividades);
    try {
      const acts = hojaAppLeerJson_('activities.json');
      const since = hojaAppFecha_(new Date(Date.now() - HOJA_APP.days * 86400000));
      const rows = (Array.isArray(acts) ? acts : [])
        .filter(a => a && a.id && String(a.start_date_local || '').slice(0, 10) >= since)
        .sort((a, b) => String(b.start_date_local).localeCompare(String(a.start_date_local)))
        .map(a => {
          const s = String(a.start_date_local || '');
          const secs = Number(a.moving_time || a.elapsed_time || 0);
          return [String(a.id), s.slice(0, 10), s.slice(11, 16), Math.round(secs / 6) / 10,
                  String(a.type || ''), String(a.name || ''), a.average_heartrate || '', a.max_heartrate || '',
                  a.icu_training_load || ''];
        });
      hojaAppEscribir_(shA, HOJA_APP.tabs.actividades, rows);
      out.actividades = rows.length;
    } catch (e) {
      out.errores.push('actividades: ' + e.message);
    }

    const shH = hojaAppPestana_(ss, 'Hoy', HOJA_APP.tabs.hoy);
    const hoy = hojaAppFecha_(new Date());
    const manana = hojaAppFecha_(new Date(Date.now() + 86400000));
    const kv = [['actualizado', Utilities.formatDate(new Date(), HOJA_APP.zone, "yyyy-MM-dd'T'HH:mm")]];
    try {
      const r = hojaAppLeerJson_('app/readiness_v3.json');
      const d = r.decision || {};
      const g = d.guidance || {};
      kv.push(['fecha_decision', r.date || ''], ['zona', d.zone || ''], ['zona_es', d.zone_es || ''],
              ['etiqueta', g.label || ''], ['rpe_max', g.rpe_max == null ? '' : g.rpe_max],
              ['volumen', g.volume || ''], ['pauta', g.text || ''],
              ['generado', r.generated_at || '']);
    } catch (e) {
      out.errores.push('decision: ' + e.message);
    }
    try {
      const cal = hojaAppLeerJson_('shift_calendar.json');
      kv.push(['turno_hoy', hojaAppTurno_(cal, hoy)], ['turno_manana', hojaAppTurno_(cal, manana)]);
    } catch (e) {
      out.errores.push('turnos: ' + e.message);
    }
    const shP = hojaAppPestana_(ss, 'Panel', HOJA_APP.tabs.panel);
    try {
      const res = UrlFetchApp.fetch(HOJA_APP.raw + 'app/panel_claude.json?t=' + Date.now(),
                                    { muteHttpExceptions: true, headers: { 'Cache-Control': 'no-cache' } });
      if (res.getResponseCode() !== 200) throw new Error('HTTP ' + res.getResponseCode());
      const text = res.getContentText('UTF-8').trim();
      JSON.parse(text);  // solo se copia si es JSON válido
      const parts = [];
      for (let i = 0; i < text.length; i += 40000) parts.push([parts.length + 1, "'" + text.slice(i, i + 40000)]);
      hojaAppEscribir_(shP, HOJA_APP.tabs.panel, parts);
      out.panel = parts.length;
    } catch (e) {
      out.errores.push('panel: ' + e.message);
    }
    kv.push(['errores', out.errores.join(' | ')]);
    hojaAppEscribir_(shH, HOJA_APP.tabs.hoy, kv);
  } finally {
    lock.releaseLock();
  }
  console.log(JSON.stringify(out));
  return out;
}

/** EJECUTAR UNA VEZ: crea las pestañas, el activador de 15 min (sin duplicados) y la primera copia. */
function instalarHojaApp() {
  const mine = ScriptApp.getProjectTriggers().filter(t => t.getHandlerFunction() === HOJA_APP.handler);
  mine.slice(1).forEach(t => ScriptApp.deleteTrigger(t));
  if (!mine.length) ScriptApp.newTrigger(HOJA_APP.handler).timeBased().everyMinutes(HOJA_APP.everyMinutes).create();
  const res = actualizarHojaApp();
  const out = { version: '9.26', trigger: HOJA_APP.handler + ' cada ' + HOJA_APP.everyMinutes + ' min', primera_copia: res };
  console.log(JSON.stringify(out));
  return out;
}
