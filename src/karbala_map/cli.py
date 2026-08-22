from __future__ import annotations

import argparse
from pathlib import Path

from .render import render_project


def main() -> None:
    parser = argparse.ArgumentParser(description="Render Karbala–Nadia map artwork")
    commands = parser.add_subparsers(dest="command", required=True)
    render = commands.add_parser("render", help="render the overview plate")
    render.add_argument("--config", type=Path, default=Path("config/project.yml"))
    render.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.command == "render":
        print(f"Wrote {render_project(args.config, args.output)}")
