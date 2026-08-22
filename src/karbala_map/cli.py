from __future__ import annotations

import argparse
from pathlib import Path

from .render import render_collection, render_project
from .routing import acquire_driving_route


def main() -> None:
    parser = argparse.ArgumentParser(description="Render Karbala–Nadia map artwork")
    commands = parser.add_subparsers(dest="command", required=True)
    render = commands.add_parser("render", help="render the overview plate")
    render.add_argument("--config", type=Path, default=Path("config/project.yml"))
    render.add_argument("--output", type=Path)
    render_all = commands.add_parser("render-all", help="render overview and detail plates")
    render_all.add_argument("--config", type=Path, default=Path("config/project.yml"))
    route = commands.add_parser("acquire-route", help="fetch the configured driving route")
    route.add_argument("--config", type=Path, default=Path("config/project.yml"))
    args = parser.parse_args()
    if args.command == "render":
        print(f"Wrote {render_project(args.config, args.output)}")
    elif args.command == "render-all":
        for output in render_collection(args.config):
            print(f"Wrote {output}")
    elif args.command == "acquire-route":
        print(f"Wrote {acquire_driving_route(args.config)}")
