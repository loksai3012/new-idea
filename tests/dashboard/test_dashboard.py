from streamlit.testing.v1 import AppTest


def test_dashboard_starts():
    app = AppTest.from_file("dashboard/app.py")
    app.run(timeout=10)
    assert not app.exception
