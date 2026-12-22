"""V9.64: el aviso de la mañana pregunta cómo se ha levantado, abre el chat de la encuesta y no enseña la decisión."""
import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest import mock
from zoneinfo import ZoneInfo

from garmin_recovery import notify, sensations as sn

TZ = ZoneInfo("Europe/Madrid")
CHAT = "https://claude.ai/chat/00000000-0000-0000-0000-000000000000"
ANSWER = {"recuperacion": "6", "sueno": "Mal", "cansancio": "Cansado", "agujetas": "Moderadas", "molestias": "Ninguna"}


@mock.patch.object(notify, "SURVEY_CHAT_URL", CHAT)
class AvisoEncuesta(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)
        (self.root / "app").mkdir()
        (self.root / "app" / "validation.json").write_text('{"status":"ok"}', encoding="utf-8")
        # 27/12 TN, 28/12 post-TN, 29/12 libre
        (self.root / "shift_calendar.json").write_text(json.dumps({"confirmed_months": ["2026-12"], "days": {
            "2026-12-25": "M", "2026-12-27": "TN"}}), encoding="utf-8")

    def msg(self, day, hhmm, sessions=(), awake=None):
        now = datetime.fromisoformat(f"{day}T{hhmm}").replace(tzinfo=TZ)
        (self.root / "morning_sleep_status.json").write_text(json.dumps({"date": day, "wake_confirmed": awake}), encoding="utf-8")
        (self.root / "app" / "readiness_v3.json").write_text(json.dumps({
            "date": day, "generated_at": now.isoformat(), "sessions_28d": list(sessions),
            "decision": {"zone": "red", "zone_es": "rojo", "guidance": {"label": "Prioriza recuperar", "rpe_max": 6}}}), encoding="utf-8")
        return notify.build_message(self.root, now)

    def asks(self, m):
        return m["title"] == "¿Cómo te has levantado?"

    def test_asks_first_and_hides_the_decision(self):
        m = self.msg("2026-12-29", "08:35")
        self.assertTrue(self.asks(m))
        self.assertEqual((m["click"], [a["label"] for a in m["actions"]]), (CHAT, ["Contestar", "Panel", "Informe"]))
        self.assertEqual(m["actions"][0]["url"], CHAT)
        self.no_leak(m)

    def no_leak(self, m):
        text = json.dumps(m, ensure_ascii=False).lower()
        for leak in ("prioriza", "rpe máx", "red_circle", "rojo", "descarga"):
            self.assertNotIn(leak, text)
        self.assertEqual(m["priority"], 3)  # la de siempre en verde y ámbar: tampoco la prioridad delata un rojo

    def test_time_follows_the_shift(self):
        for day, hhmm, want in (("2026-12-25", "08:35", True), ("2026-12-27", "08:35", True), ("2026-12-27", "09:08", True),
                                ("2026-12-28", "22:50", False), ("2026-12-29", "16:50", False)):
            with self.subTest(day=day, hhmm=hhmm):
                self.assertEqual(self.asks(self.msg(day, hhmm)), want)

    def test_after_a_night_shift_it_waits_until_he_wakes_up(self):
        for hhmm in ("08:35", "11:48"):  # 6 de las 12 TN hasta el 22/12 ya salían en rojo a las 08:35, sin haber dormido
            m = self.msg("2026-12-28", hhmm, awake=False)
            self.assertFalse(self.asks(m))
            self.assertIn("primero duerme", m["message"])
            self.assertEqual([a["label"] for a in m["actions"]], ["Panel", "Informe"])
            self.no_leak(m)
        self.assertTrue(self.asks(self.msg("2026-12-28", "11:42", awake=True)))
        self.assertTrue(self.asks(self.msg("2026-12-28", "14:20", awake=False)))  # el reloj no detectó el sueño
        self.assertIn("Prioriza", self.msg("2026-12-28", "18:10", awake=True)["message"])

    def test_once_answered_the_decision_is_back(self):
        sn.record(self.root, "2026-12-29", {k: v for k, v in ANSWER.items() if k != "recuperacion"}, time="08:40", moment=sn.MORNING)
        self.assertTrue(self.asks(self.msg("2026-12-29", "09:08")))  # sin la recuperación de 0 a 10 no está contestada
        sn.record(self.root, "2026-12-29", ANSWER, time="08:45", moment=sn.MORNING)
        m = self.msg("2026-12-29", "09:08")
        self.assertIn("Prioriza recuperar · RPE máx. 6", m["message"])
        self.assertEqual([a["label"] for a in m["actions"]], ["Panel", "Informe"])

    def test_not_after_training(self):
        self.assertFalse(self.asks(self.msg("2026-12-29", "10:30", [{"date": "2026-12-29", "rpe": 8}])))
        self.assertTrue(self.asks(self.msg("2026-12-29", "10:30", [{"date": "2026-12-29", "removed": 1}, {"date": "2026-12-28"}])))

    def test_without_chat_the_usual_message(self):
        with mock.patch.object(notify, "SURVEY_CHAT_URL", ""):
            self.assertFalse(self.asks(self.msg("2026-12-29", "08:35")))


class Enlace(unittest.TestCase):
    def test_link_is_a_claude_chat(self):
        self.assertRegex(notify.SURVEY_CHAT_URL, r"^https://claude\.ai/chat/[0-9a-f-]{36}$")


if __name__ == "__main__":
    unittest.main()
