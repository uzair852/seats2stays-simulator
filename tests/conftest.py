import json
import socket
import sys
import threading
import time
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


# ---- browser tests (Phase 4): one app server and one Chromium for the whole run; every test gets its own fresh page.
@pytest.fixture(scope="session")
def app_url():
    uvicorn = pytest.importorskip("uvicorn")
    from atp import api
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
    server = uvicorn.Server(uvicorn.Config(api.app, host="127.0.0.1", port=port, log_level="warning"))
    threading.Thread(target=server.run, daemon=True).start()
    for _ in range(300):
        if server.started:
            break
        time.sleep(0.1)
    yield f"http://127.0.0.1:{port}"
    server.should_exit = True


@pytest.fixture(scope="session")
def browser():
    sync = pytest.importorskip("playwright.sync_api")
    p = sync.sync_playwright().start()
    try:
        b = p.chromium.launch()
    except Exception as e:                                        # no browser on this machine
        p.stop(); pytest.skip(f"no Chromium: {e}")
    yield b
    b.close(); p.stop()


@pytest.fixture
def page(browser, app_url):
    """A fresh page on the loaded app. page.errors: console errors; page.posts: the JSON bodies of every POST so far."""
    ctx = browser.new_context(viewport={"width": 1440, "height": 1000}, accept_downloads=True)
    pg = ctx.new_page()
    pg.errors, pg.posts = [], []
    pg.on("console", lambda m: m.type == "error" and pg.errors.append(m.text))
    pg.on("pageerror", lambda e: pg.errors.append(str(e)))
    pg.on("request", lambda r: r.method == "POST" and pg.posts.append((r.url.rsplit("/", 1)[-1], json.loads(r.post_data or "null"))))
    pg.goto(app_url + "/")
    pg.wait_for_selector("body[data-ready='1']", timeout=60000)
    pg.api = lambda path, body=None: pg.evaluate(
        "([p, b]) => fetch(p, b === null ? {} : {method: 'POST', headers: {'content-type': 'application/json'}, body: JSON.stringify(b)}).then(r => r.json())", [path, body])
    yield pg
    ctx.close()
