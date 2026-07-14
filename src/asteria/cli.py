from __future__ import annotations

import argparse
import asyncio
import logging
import sys
from pathlib import Path

from asteria import __version__
from asteria.config import load_config
from asteria.core import Engine


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="asteria", description="Asteria AI Audio Middleware")
    parser.add_argument("--version", action="version", version=f"asteria {__version__}")
    sub = parser.add_subparsers(dest="command")

    run_parser = sub.add_parser("run", help="Run the engine with a YAML config")
    run_parser.add_argument(
        "--config",
        default="config/default.yaml",
        help="Path to YAML config (default: config/default.yaml)",
    )

    sub.add_parser("info", help="Show package version and default paths")
    return parser


async def _run_engine(config_path: str) -> int:
    # Wiring of concrete plugins happens in later MVP phases via assembly module.
    from asteria.runtime import build_engine

    config = load_config(config_path)
    engine = build_engine(config)
    await engine.start()
    try:
        # File inputs finish themselves; mic/api run until interrupted.
        await _wait_until_idle(engine)
    except KeyboardInterrupt:
        pass
    finally:
        await engine.stop()
    return 0


async def _wait_until_idle(engine: Engine) -> None:
    """Block until inputs finish or interruption."""
    idle = getattr(engine, "wait_finished", None)
    if callable(idle):
        await idle()
        return
    while engine.running:
        await asyncio.sleep(0.25)


def main(argv: list[str] | None = None) -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "info" or args.command is None:
        print(f"asteria {__version__}")
        print(f"cwd={Path.cwd()}")
        if args.command is None and argv != []:
            parser.print_help()
        raise SystemExit(0)

    if args.command == "run":
        raise SystemExit(asyncio.run(_run_engine(args.config)))

    parser.print_help()
    raise SystemExit(1)


if __name__ == "__main__":
    main(sys.argv[1:])
