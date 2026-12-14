from ops_port_sentinel import Sentinel, backoff_delays, file_probe, wait_for_file
from ops_port_sentinel.cli import main


def test_backoff_sequence():
    assert backoff_delays(0.5, 2.0, 3.0, count=5) == [0.5, 1.0, 2.0, 3.0, 3.0]


def test_sentinel_recovers_after_failures():
    calls = {"n": 0}

    def probe():
        calls["n"] += 1
        return calls["n"] >= 3

    sentinel = Sentinel(probe, timeout_seconds=10, sleeper=lambda _: None, clock=lambda: 0)
    # clock stuck at 0 is fine here: attempts grow until probe succeeds.
    result = sentinel.wait()
    assert result["ready"] is True
    assert calls["n"] == 3


def test_file_probe_and_timeout(tmp_path):
    target = tmp_path / "ready.txt"
    assert file_probe(target) is False
    target.write_text("x")
    assert file_probe(target) is True
    result = wait_for_file(tmp_path / "missing.txt", timeout_seconds=0.05)
    assert result["ready"] is False


def test_cli_file(tmp_path, capsys):
    target = tmp_path / "ok.txt"
    target.write_text("x")
    assert main(["file", str(target), "--json"]) == 0
    assert '"ready": true' in capsys.readouterr().out
