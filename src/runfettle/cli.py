import argparse
import getpass
import json
import sqlite3
import sys
import time
from pathlib import Path
from tempfile import NamedTemporaryFile

from waitress import serve

from .accounts import add_user, disable_user
from .connector import serve as serve_connector
from .contracts import ROLES, ROUTES, Invalid, dump, fields, identifier, read_json, telemetry, text
from .control import get_run
from .demo import seed
from .inference import LocalModel
from .replay import replay
from .settings import Settings
from .web import app_for
from .worker import step


def import_objects(db, file_path):
    with file_path.open("rb") as stream:
        raw = stream.read(1_000_001)
    if len(raw) > 1_000_000:
        raise Invalid("import exceeds the byte limit")
    data = read_json(raw)
    if not isinstance(data, list) or not 1 <= len(data) <= 300:
        raise Invalid("import must have 1 to 300 records")
    assembled = {}
    for obj in data:
        fields(obj, "key", "type", "title", "body", "facts")
        key, kind = identifier(obj["key"]), identifier(obj["type"])
        if key in assembled or kind not in ROUTES:
            raise Invalid("invalid type or duplicate identity in import batch")
        facts = obj["facts"]
        if kind == "investigation":
            facts = dump(telemetry(facts))
        elif facts is not None:
            raise Invalid("only investigation records accept telemetry")
        assembled[key] = (kind, text(obj["title"], 160), text(obj["body"], 1200), facts)
    with db.connect(write=True) as conn:
        for key, values in assembled.items():
            current = conn.execute(
                "SELECT type,title,body,facts FROM objects WHERE key=?", (key,)
            ).fetchone()
            if current is None:
                conn.execute("INSERT INTO objects VALUES (?,?,?,?,1,NULL,?)", (key, *values))
            elif values[0] != current["type"]:
                raise Invalid("object type cannot change under the same key")
            elif tuple(current) != values:
                conn.execute(
                    "UPDATE objects SET title=?,body=?,facts=?,revision=revision+1 WHERE key=?",
                    (*values[1:], key),
                )
    return len(assembled)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="runfettle")
    parser.add_argument("--state", type=Path, default=Path("runfettle-state"))
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init")
    init.add_argument("--sample", action="store_true")
    model = sub.add_parser("model-config")
    for arg in ("endpoint", "alias", "weights", "runtime"):
        model.add_argument(arg)
    user = sub.add_parser("user-add")
    user.add_argument("name")
    user.add_argument("role", choices=sorted(ROLES))
    disable = sub.add_parser("user-disable")
    disable.add_argument("name")
    load = sub.add_parser("import-objects")
    load.add_argument("path", type=Path)
    worker = sub.add_parser("worker")
    worker.add_argument("--once", action="store_true")
    web = sub.add_parser("serve")
    web.add_argument("--port", type=int, default=8034)
    web.add_argument("--secure-cookie", action="store_true")
    web.add_argument("--host-header", action="append", default=[])
    sub.add_parser("mcp-stdio")
    effect = sub.add_parser("effect-status")
    effect.add_argument("run_id")
    recorded = sub.add_parser("replay")
    recorded.add_argument("path", type=Path)
    args = parser.parse_args(argv)
    settings = Settings(args.state.resolve())
    try:
        if args.command == "replay":
            with args.path.open("rb") as stream:
                data = stream.read(200_001)
            if len(data) > 200_000:
                raise Invalid("replay file exceeds its byte limit")
            print(json.dumps(replay(read_json(data)), indent=2))
            return 0
        if args.command == "init":
            settings.root.mkdir(mode=0o700, parents=True, exist_ok=True)
            settings.control.migrate()
            settings.connector.migrate("connector.sql")
            if args.sample:
                with settings.connector.connect(write=True) as conn:
                    seed(conn)
            return 0
        if not settings.control.path.is_file() or not settings.connector.path.is_file():
            raise Invalid("initialize the state directory first")
        if args.command == "model-config":
            cfg = {key: getattr(args, key) for key in ("endpoint", "alias", "weights", "runtime")}
            LocalModel(**cfg).check()
            output = settings.root / "model.json"
            with NamedTemporaryFile(
                dir=settings.root, mode="w", prefix=".model-", delete=False
            ) as pending:
                scratch = Path(pending.name)
                try:
                    pending.write(dump(cfg) + "\n")
                    pending.flush()
                    scratch.replace(output)
                finally:
                    scratch.unlink(missing_ok=True)
        elif args.command == "user-add":
            if not sys.stdin.isatty():
                raise Invalid("run account setup in a terminal")
            password = getpass.getpass("New password: ")
            if password != getpass.getpass("Confirm password: "):
                raise Invalid("passwords differ")
            add_user(settings.control, args.name, args.role, password)
        elif args.command == "user-disable":
            disable_user(settings.control, args.name)
        elif args.command == "import-objects":
            print(f"Imported {import_objects(settings.connector, args.path)} connector records.")
        elif args.command == "effect-status":
            with settings.control.connect() as conn:
                record = get_run(conn, identifier(args.run_id))
                receipt_id = record["effect_id"]
            with settings.connector.connect() as conn:
                row = conn.execute(
                    "SELECT receipt FROM effects WHERE id=?", (receipt_id,)
                ).fetchone()
            print(
                json.dumps(
                    {
                        "run": args.run_id,
                        "state": record["status"],
                        "effect": receipt_id,
                        "receipt": json.loads(row["receipt"]) if row else None,
                    },
                    indent=2,
                )
            )
        elif args.command == "mcp-stdio":
            serve_connector(settings.connector)
        elif args.command == "worker":
            model = settings.model()
            while True:
                executed = step(settings.control, settings.connector.path, model)
                if args.once:
                    break
                if not executed:
                    time.sleep(0.5)
        elif args.command == "serve":
            if not 1024 <= args.port <= 65535:
                raise Invalid("port must be between 1024 and 65535")
            hosts = tuple(args.host_header) or ("127.0.0.1",)
            serve(
                app_for(settings.control, settings.model(), secure=args.secure_cookie, hosts=hosts),
                host="127.0.0.1",
                port=args.port,
                threads=5,
                connection_limit=64,
                channel_timeout=30,
                clear_untrusted_proxy_headers=True,
                max_request_body_size=8192,
                max_request_header_size=16384,
                expose_tracebacks=False,
            )
        return 0
    except KeyboardInterrupt:
        return 130
    except (ValueError, OSError, sqlite3.Error) as exc:
        if isinstance(exc, sqlite3.Error):
            print(
                f"Database error: {getattr(exc, 'sqlite_errorname', type(exc).__name__)}",
                file=sys.stderr,
            )
        elif isinstance(exc, OSError):
            print(
                f"Filesystem or service error: {exc.strerror or type(exc).__name__}",
                file=sys.stderr,
            )
        else:
            print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
