import json
import os
import signal
import threading
from pathlib import Path
from tempfile import TemporaryDirectory

from waitress import create_server

from runfettle.accounts import add_user
from runfettle.demo import seed
from runfettle.inference import LocalModel
from runfettle.settings import Settings
from runfettle.web import app_for
from runfettle.worker import step


def serve_fixture():
    model = LocalModel(**json.loads(os.environ["RUNFETTLE_BROWSER_MODEL"]))
    model.check()
    with TemporaryDirectory(prefix="runfettle-browser-") as root:
        settings = Settings(Path(root))
        settings.control.migrate()
        settings.connector.migrate("connector.sql")
        with settings.connector.connect(write=True) as conn:
            seed(conn)
        for actor, role in (("tess", "developer"), ("mira", "reviewer"), ("riley", "operator")):
            add_user(settings.control, actor, role, os.environ["RUNFETTLE_BROWSER_PASSWORD"])
        stopping = threading.Event()

        def work():
            while not stopping.is_set():
                if not step(settings.control, settings.connector.path, model):
                    stopping.wait(0.12)

        worker = threading.Thread(target=work, name="fixture-worker", daemon=True)
        worker.start()
        desk = create_server(app_for(settings.control, model), host="127.0.0.1", port=0, threads=4)
        try:
            print(json.dumps({"url": f"http://127.0.0.1:{desk.effective_port}"}), flush=True)
            desk.run()
        finally:
            stopping.set()
            worker.join(timeout=14)
            desk.close()


def stop(_signum, _frame):
    raise KeyboardInterrupt


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, stop)
    try:
        serve_fixture()
    except KeyboardInterrupt:
        pass
