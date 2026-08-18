from jarvis.skills import apps


def test_aliases_map_common_names():
    # A few sanity checks — voice-friendly names resolve to the actual exe base
    assert apps.ALIASES["vscode"] == "code"
    assert apps.ALIASES["vs code"] == "code"
    assert apps.ALIASES["word"] == "winword"
    assert apps.ALIASES["calculator"] == "calc"


def test_open_application_uses_os_startfile(monkeypatch):
    calls = []
    monkeypatch.setattr(apps.os, "startfile", lambda p: calls.append(p))

    msg = apps.open_application("Chrome")

    assert calls == ["chrome"]
    assert "Chrome" in msg


def test_open_application_rejects_unknown_apps(monkeypatch):
    # An app not in ALIASES/EXPLICIT_PATHS must not be launched — this closes
    # the shell=True code-injection surface from the previous version.
    calls = []
    monkeypatch.setattr(apps.os, "startfile", lambda p: calls.append(p))

    msg = apps.open_application("some_random_untrusted_app; rm -rf /")

    assert calls == [], "Rejected app should never reach os.startfile"
    assert "allowlist" in msg


def test_close_application_calls_taskkill_with_exe(monkeypatch):
    calls = []

    def fake_run(args, **kwargs):
        calls.append(args)

        class R:
            returncode = 0

        return R()

    monkeypatch.setattr(apps.subprocess, "run", fake_run)

    apps.close_application("notepad")

    assert calls == [["taskkill", "/F", "/IM", "notepad.exe"]]
