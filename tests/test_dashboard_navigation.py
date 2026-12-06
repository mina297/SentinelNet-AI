"""Smoke checks for Linux-compatible page discovery and the existing demo."""
from pathlib import Path

from streamlit.testing.v1 import AppTest


ROOT = Path(__file__).resolve().parents[1]
DASHBOARD = ROOT / "dashboard"


def test_page_directory_uses_linux_compatible_casing():
    # Path.exists() alone cannot detect this regression on Windows.
    names = {path.name for path in DASHBOARD.iterdir() if path.is_dir()}
    assert "pages" in names
    assert "Pages" not in names
    assert {path.name for path in (DASHBOARD / "pages").glob("*.py")} == {
        "Data_analysis.py",
        "Attack_insights.py",
    }


def test_three_pages_and_prediction_explanation():
    app = AppTest.from_file(str(DASHBOARD / "app.py")).run(timeout=90)
    assert not app.exception, [error.message for error in app.exception]

    for page, title in [
        ("pages/Data_analysis.py", "Data Analysis"),
        ("pages/Attack_insights.py", "Attack Insights"),
    ]:
        app.switch_page(page).run(timeout=90)
        assert not app.exception, [error.message for error in app.exception]
        assert not app.error, [error.value for error in app.error]
        assert any(title in heading.value for heading in app.title)

    app.switch_page("app.py").run(timeout=90)
    app.button[0].click().run(timeout=90)
    assert not app.exception, [error.message for error in app.exception]
    assert any("Model confidence:" in item.value for item in app.markdown)
    assert any("Most important feature:" in item.value for item in app.markdown)
