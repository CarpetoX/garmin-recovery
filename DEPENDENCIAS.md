# Mapa de dependencias del paquete

Generado por `python -m garmin_recovery.deps_map` (V9.48). No lo edites a mano: regenéralo al añadir o quitar módulos.

139 módulos · 45 lanzados directamente por los workflows · 0 sin uso en la cadena.

## Módulos de los que más dependen otros

Un cambio en estos afecta a más partes: pruébalos con más cuidado.

| Módulo | Lo usan |
|---|---|
| `optional_blocks` | 12: advanced_context, backtest, discomfort, fullreport, improvement, informe_noche, ledger_archive, longitudinal, notify, panel_v9, report, site |
| `sensations` | 12: backtest, discomfort, fullreport, improvement, notify, panel_claude, panel_v9, pipeline, registros_hoja, report, visual_report, weekly_checks |
| `shift_calendar` | 11: advanced, advanced_context, advanced_quality, crossfit, fullreport, improvement, longitudinal, notify, panel_v9, recovery_context, recovery_forecast |
| `advanced_core` | 8: advanced, advanced_baselines, advanced_context, advanced_hrr, advanced_load, advanced_models, advanced_quality, advanced_recovery |
| `discomfort` | 8: fullreport, improvement, informe_noche, panel_v9, pipeline, report, visual_report, weekly_checks |
| `config` | 7: fullreport, improvement, notify, pipeline, site, webreport, weekly_compare |
| `sleep_stages` | 6: fullreport, garmin_sleep_history, panel_v9, pipeline, report, visual_report |
| `weekly_checks` | 6: improvement, muscle_recovery, notify, panel_claude, registros_hoja, site |
| `progression` | 5: muscle_recovery, panel_claude, session_kind, site, training_blocks |
| `records` | 5: history, pipeline, rendimiento, rpe_enrichment, session_effort |
| `segments` | 5: crossfit, data_quality, records, rpe_enrichment, training_blocks |
| `stats` | 5: backtest, load, quality, readiness, records |

## No alcanzables desde la cadena

Solo los usan las pruebas; candidatos a retirar con su prueba.

- ninguno

## Descarga de Garmin (Sync)

| Módulo | Lanzado por | Importa |
|---|---|---|
| `backup` | backup-monthly.yml | — |
| `garmin_activity_metrics` | garmin-heart-rate.yml | — |
| `garmin_full` | garmin-heart-rate.yml | garmin_metrics |
| `garmin_hr_timeline` | garmin-heart-rate.yml | — |
| `garmin_hrv_timeline` | garmin-heart-rate.yml | — |
| `garmin_insights` | — | — |
| `garmin_metrics` | garmin-heart-rate.yml | token_health |
| `garmin_runs` | garmin-heart-rate.yml | — |
| `garmin_sleep_history` | garmin-heart-rate.yml | sleep_stages |
| `sync_daily_analysis` | sync.yml | — |
| `sync_fetch_activities` | sync.yml | ingest |
| `sync_fetch_wellness` | sync.yml | ingest |
| `sync_guard` | sync.yml | — |
| `sync_origin_ledger` | crossfit-insights.yml | — |
| `token_health` | — | — |
| `token_writeback` | garmin-heart-rate.yml, longterm-history.yml | — |

## Modelos de recuperación

| Módulo | Lanzado por | Importa |
|---|---|---|
| `advanced` | — | advanced_baselines, advanced_context, advanced_core, advanced_hrr, advanced_load, advanced_models, advanced_quality, advanced_recovery, hr_curves, shift_calendar |
| `advanced_baselines` | — | advanced_core |
| `advanced_context` | — | advanced_core, optional_blocks, shift_calendar |
| `advanced_core` | — | — |
| `advanced_hrr` | — | advanced_core |
| `advanced_load` | — | advanced_core |
| `advanced_models` | — | advanced_core |
| `advanced_quality` | — | advanced_core, shift_calendar |
| `advanced_recovery` | — | advanced_core, advanced_models |
| `backtest` | — | optional_blocks, report, sensations, stats, wod_estimate |
| `convergence_domains` | — | — |
| `correlations` | — | — |
| `decision` | — | — |
| `history` | — | records |
| `load` | — | stats |
| `longterm_history` | longterm-history.yml | garmin_sleep_history |
| `morning_sleep_gate` | advanced-analytics-rpe.yml | — |
| `muscle_recovery` | — | muscle_load, progression, weekly_checks |
| `quality` | — | sources, stats |
| `readiness` | — | stats |
| `recovery_context` | — | shift_calendar |
| `recovery_forecast` | — | shift_calendar |
| `recovery_v23` | — | — |
| `recovery_v231` | — | recovery_v23 |
| `signals` | — | — |
| `sleep_integration` | crossfit-insights.yml | delivery_gate |
| `sleep_need` | — | — |
| `sleep_stages` | — | — |
| `stats` | — | — |
| `zone_calibration` | — | correlations |

## Entrenamiento y CrossFit

| Módulo | Lanzado por | Importa |
|---|---|---|
| `activity_crosscheck` | — | — |
| `athlete_progress` | — | — |
| `coaching` | — | — |
| `crossfit` | crossfit-insights.yml | data_quality, muscle_load, report_audit, rpe_cycle_snapshot, segments, shift_calendar, tonnage, training_extensions |
| `discomfort` | — | optional_blocks, sensations |
| `exercise_catalog` | — | — |
| `heavy_streak` | — | exercise_catalog, muscle_load |
| `hr_curves` | — | — |
| `improvement` | — | config, discomfort, muscle_recovery, optional_blocks, recovery_forecast, sensations, shift_calendar, sleep_need, week_plan, weekly_checks, weekly_compare |
| `lift_estimate` | — | wod_compare, wod_estimate |
| `longitudinal` | — | athlete_progress, coaching, optional_blocks, shift_calendar |
| `muscle_load` | — | exercise_catalog, tonnage |
| `performance_enhancements` | crossfit-insights.yml | — |
| `pr_records` | — | — |
| `progression` | crossfit-insights.yml | exercise_catalog, tonnage |
| `records` | — | quality, reliability, segments, stats |
| `registros_hoja` | advanced-analytics-rpe.yml, sync.yml | coaching, sensations, weekly_checks |
| `rendimiento` | — | records, tonnage |
| `rest_days` | — | — |
| `rpe_cycle_snapshot` | — | — |
| `rpe_enrichment` | advanced-analytics-rpe.yml | advanced, records, rpe_cycle_snapshot, segments |
| `running` | — | garmin_insights |
| `segments` | — | — |
| `sensations` | — | — |
| `session_effort` | — | backtest, history, records, report |
| `session_kind` | — | progression |
| `shift_calendar` | garmin-ci.yml | — |
| `split_detect` | — | — |
| `strength_patterns` | — | — |
| `strength_progress` | — | — |
| `tonnage` | — | — |
| `training_blocks` | — | progression, segments, session_kind, wod_compare |
| `training_extensions` | — | — |
| `training_trends` | crossfit-insights.yml | performance_enhancements, performance_report |
| `week_plan` | — | — |
| `weight` | — | — |
| `wod_compare` | — | — |
| `wod_estimate` | — | wod_compare |

## Certificado, cadena y monitor

| Módulo | Lanzado por | Importa |
|---|---|---|
| `alerts` | — | notify |
| `archive_report_cycles` | garmin-ci.yml | — |
| `config` | — | — |
| `cycle_delivery` | monitor-monthly.yml | — |
| `cycle_guard` | — | — |
| `cycle_integration` | — | cycle_guard |
| `cycle_observer` | monitor-monthly.yml | cycle_integration |
| `data_quality` | — | segments |
| `delivery_gate` | — | ledger_safety |
| `deps_map` | — | — |
| `dispatch_auth` | sync.yml | — |
| `ingest` | — | — |
| `json_contracts` | crossfit-insights.yml | — |
| `ledger_archive` | crossfit-insights.yml | archive_report_cycles, ledger_safety, optional_blocks |
| `ledger_light` | crossfit-insights.yml | archive_report_cycles, ledger_archive |
| `ledger_safety` | — | archive_report_cycles |
| `monitor` | monitor-monthly.yml | monitor_v231 |
| `monitor_clarity` | garmin-ci.yml, monitor-monthly.yml | — |
| `monitor_v231` | garmin-ci.yml | ops_metrics, sync_origin_ledger |
| `ops_metrics` | — | — |
| `optional_blocks` | — | — |
| `origin_integration` | monitor-monthly.yml | origin_monitor |
| `origin_monitor` | — | — |
| `pipeline` | — | backtest, config, decision, discomfort, history, load, quality, readiness, records, report, rest_days, sensations, sleep_stages, sources |
| `pipeline_lineage` | advanced-analytics-rpe.yml, crossfit-insights.yml, garmin-heart-rate.yml, sync.yml | — |
| `pipeline_regression_tests` | advanced-analytics-rpe.yml, crossfit-insights.yml, garmin-ci.yml | convergence_domains |
| `publish_gate` | crossfit-insights.yml | — |
| `reliability` | advanced-analytics-rpe.yml | convergence_domains, recovery_v231 |
| `reliability_history` | monitor-monthly.yml | ledger_archive |
| `report_audit` | — | — |
| `report_monitor` | monitor-monthly.yml | — |
| `source_health` | — | — |
| `sources` | — | — |
| `validate` | — | decision, readiness |
| `validate_performance` | crossfit-insights.yml | — |
| `validate_pipeline` | advanced-analytics-rpe.yml | reliability |

## Web y avisos

| Módulo | Lanzado por | Importa |
|---|---|---|
| `ai_analysis` | — | — |
| `brief` | — | — |
| `fullreport` | — | activity_crosscheck, config, correlations, discomfort, improvement, muscle_recovery, optional_blocks, running, sensations, session_effort, shift_calendar, sleep_need, sleep_stages, source_health, strength_patterns, strength_progress, training_blocks, why_changed, zone_calibration |
| `informe_noche` | — | ai_analysis, discomfort, mdhtml, optional_blocks, panel_v9, visual_report |
| `legacy_cards` | — | running |
| `mdhtml` | — | — |
| `notify` | — | config, improvement, optional_blocks, panel_claude, pr_records, sensations, shift_calendar, sleep_need, week_plan, weekly_checks |
| `notify_claude_routine` | crossfit-insights.yml, garmin-ci.yml | — |
| `panel_claude` | crossfit-insights.yml | coaching, improvement, longitudinal, pr_records, progression, sensations, week_plan, weekly_checks, wod_estimate |
| `panel_v9` | — | brief, coaching, decision, discomfort, heavy_streak, informe_noche, legacy_cards, lift_estimate, longitudinal, longterm_history, optional_blocks, pr_records, sensations, shift_calendar, sleep_stages, training_blocks, visual_report, week_plan |
| `performance_report` | — | — |
| `report` | — | decision, discomfort, fullreport, optional_blocks, readiness, recovery_forecast, sensations, session_effort, session_kind, sleep_stages, week_plan, weekly |
| `site` | — | ai_analysis, athlete_progress, config, garmin_insights, improvement, informe_noche, lift_estimate, mdhtml, notify, optional_blocks, panel_v9, progression, recovery_context, recovery_forecast, rendimiento, running, signals, sleep_need, split_detect, training_blocks, visual_report, webreport, weekly, weekly_checks, weight, why_changed, wod_estimate |
| `visual_report` | — | discomfort, sensations, sleep_stages |
| `webreport` | — | config, mdhtml |
| `weekly` | — | readiness |
| `weekly_checks` | — | discomfort, exercise_catalog, sensations |
| `weekly_compare` | — | config |
| `why_changed` | — | — |
