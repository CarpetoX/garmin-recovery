# Guía: renovar el acceso a Garmin

La app usa dos secretos de GitHub (*Settings → Secrets and variables → Actions*):

| Secreto | Qué es | Cuándo se renueva |
|---|---|---|
| `GARMIN_TOKENS_B64` | La sesión de Garmin Connect (base64 de `garmin_tokens.json`). | Se renueva y se guarda sola en cada Sync (V9.16). A mano solo si Garmin la rechaza. |
| `GARMIN_SECRET_WRITER` | Token *fine-grained* de GitHub que permite a la app guardar el anterior. | A mano, antes de que caduque. La app avisa 14 días antes (V9.20). |

## Avisos que llevan aquí

- **`garmin_fail` / `garmin`**: Garmin rechaza el acceso o deja de dar datos → renueva `GARMIN_TOKENS_B64` (apartado 1).
- **`token_save`**: Garmin renovó la sesión pero no se pudo guardar, falta `GARMIN_SECRET_WRITER` o ya no funciona → revisa o crea de nuevo `GARMIN_SECRET_WRITER` (apartado 2). Si además Garmin ya rechaza el acceso, haz también el apartado 1.
- **`writer_expiry`**: `GARMIN_SECRET_WRITER` caduca en 14 días o menos → apartado 2.

Los avisos llegan como issue en GitHub («⚠️ Garmin Recovery: atención necesaria») y, desde la vigilancia programada, al móvil por ntfy. Se cierran solos en cuanto un Sync va bien.

## 1. Renovar `GARMIN_TOKENS_B64`

Usa `garminconnect==0.3.22`, la misma versión que los workflows (desde V9.51). Un token creado con la 0.3.17 también vale: las dos guardan el mismo `garmin_tokens.json` (`di_token`, `di_refresh_token`, `di_client_id`).

**En el PC** (entorno `~/garmin-env`):

1. Activa el entorno y ejecuta `token_garmin.py`. Inicia sesión con tu correo, contraseña y el código MFA si lo pide.
2. El script deja el base64 de `garmin_tokens.json` (por ejemplo en `~/token.txt`).

**En el móvil con Termux** (si no tienes el PC):

1. Ejecuta el mismo script en Termux.
2. Copia el resultado con `termux-clipboard-set < ~/token.txt`.

Si no tienes el script a mano: con `garminconnect==0.3.22`, `Garmin(email, contraseña, prompt_mfa=…)` y `login(<carpeta>)`, y luego el base64 de `<carpeta>/garmin_tokens.json`.

**Después:** pega el texto completo en GitHub → secreto `GARMIN_TOKENS_B64` → *Update secret*. Lanza un Sync (*Actions → Garmin Recovery Sync → Run workflow*) y comprueba que *Heart Rate Enrichment* termina en verde.

No pegues el token en chats, issues ni archivos del repositorio.

## 2. Renovar `GARMIN_SECRET_WRITER`

1. GitHub → foto de perfil → *Settings → Developer settings → Personal access tokens → Fine-grained tokens → Generate new token* (o *Regenerate* sobre el actual).
2. **Repository access:** *Only select repositories* → `garmin-recovery`.
3. **Permissions → Repository → Secrets:** *Read and write*. Nada más.
4. **Expiration:** la más larga que permita GitHub. La app avisará 14 días antes.
5. Copia el token y guárdalo en el repositorio → secreto `GARMIN_SECRET_WRITER` → *Update secret*.
6. Lanza un Sync. En el paso «Guardar el token de Garmin renovado» del *Heart Rate Enrichment*, la línea final debe mostrar `"writer": {"state": "ok", …}` con la nueva fecha (o `no_expiry`).

## Cómo comprobar que todo está bien

En `garmin_status.json` (rama `main`), la clave `token_writeback` muestra el último resultado:

- `result`: `updated` (guardado), `unchanged` (no hacía falta), `error` o `missing_writer`.
- `writer.state`: `ok` con `expires` y `days_left`, `no_expiry`, `invalid` (caducado o revocado), `missing` o `error` (fallo de red; no avisa).
