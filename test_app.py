from streamlit.testing.v1 import AppTest


def test_streamlit_app_starts_without_exception():
    """Smoke-test the dashboard before attempting a real image inspection."""
    app = AppTest.from_file("app.py").run()

    assert not app.exception, [
        exception.message for exception in app.exception
    ]
