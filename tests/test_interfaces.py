from fastapi.testclient import TestClient

from agentkit.api import app
from agentkit.cli import main


def test_cli_list_and_markdown_catalogue(capsys):
    assert main(["list"]) == 0
    assert "50 agents" in capsys.readouterr().out
    assert main(["list", "--markdown"]) == 0
    assert "| [`invoice-processor`](agents/business/invoice-processor)" in capsys.readouterr().out


def test_cli_run_mock_writes_outputs(tmp_path, capsys):
    assert main(["run", "invoice-processor", "--mock", "-o", str(tmp_path)]) == 0
    assert (tmp_path / "result.json").exists() and (tmp_path / "report.md").exists()


def test_cli_without_key_fails_cleanly(monkeypatch, capsys):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setattr("agentkit.cli.load_dotenv", lambda: None, raising=False)
    assert main(["run", "grammar-corrector", "--text", "hi"]) == 2
    assert "OPENAI_API_KEY" in capsys.readouterr().err
    assert main(["run", "no-such-agent"]) == 1


def test_api(monkeypatch):
    monkeypatch.setenv("AGENT_MOCK", "1")
    client = TestClient(app)
    agents = client.get("/agents").json()
    assert len(agents) == 50
    ok = client.post("/agents/grammar-corrector/run", json={"inputs": {"text": "their going"}})
    assert ok.status_code == 200 and set(ok.json()["output"]) == {"corrected_text", "notes"}
    assert client.post("/agents/resume-optimizer/run", json={"inputs": {"resume": "x"}}).status_code == 422
    assert client.post("/agents/unknown/run", json={"inputs": {}}).status_code == 404
