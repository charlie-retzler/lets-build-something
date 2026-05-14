from typer.testing import CliRunner
from app.main import app

runner = CliRunner()


def test_hello_default():
    result = runner.invoke(app, [])
    assert result.exit_code == 0
    assert "Hello" in result.output


def test_hello_named():
    result = runner.invoke(app, ["--name", "Alice"])
    assert result.exit_code == 0
    assert "Alice" in result.output
