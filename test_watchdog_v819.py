from garmin_recovery.notify import watchdog_message, main_watchdog


def test_watchdog_message_names_slot_and_fix():
    m = watchdog_message("08:30")
    assert "08:30" in m["title"]
    assert "instalarActivadoresGarmin" in m["message"]
    assert m["priority"] == 4


def test_watchdog_without_topic_is_noop(monkeypatch, capsys):
    monkeypatch.delenv("NTFY_TOPIC", raising=False)
    assert main_watchdog("16:45") == 0
    assert "sin_tema" in capsys.readouterr().out
