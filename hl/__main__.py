"""CLI.

  python3 -m hl new "<video file>" --game valorant [--name "My Stream"]
  python3 -m hl run "<name>" [--budget 160]      # repeat until ALL DONE (0 = no time limit)
  python3 -m hl approve "<name>"
  python3 -m hl status "<name>"
  python3 -m hl reset-render "<name>"
  python3 -m hl list
"""
import argparse

from . import pipeline
from .util import RAW_DIR, WORK_DIR


def main():
    ap = argparse.ArgumentParser(prog="hl")
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new")
    n.add_argument("video")
    n.add_argument("--game", required=True)
    n.add_argument("--name")
    r = sub.add_parser("run")
    r.add_argument("name")
    r.add_argument("--budget", type=float, default=160)
    for c in ("approve", "status", "reset-render"):
        sub.add_parser(c).add_argument("name")
    sub.add_parser("list")
    a = ap.parse_args()
    if a.cmd == "new":
        pipeline.new(a.video, a.game, a.name)
    elif a.cmd == "run":
        pipeline.run_job(a.name, a.budget or None)
    elif a.cmd == "approve":
        pipeline.approve(a.name)
    elif a.cmd == "status":
        pipeline.status(a.name)
    elif a.cmd == "reset-render":
        pipeline.reset_render(a.name)
    elif a.cmd == "list":
        print("Raw streams:")
        for p in sorted(RAW_DIR.glob("*")):
            if p.suffix.lower() in (".mp4", ".mkv", ".mov", ".webm", ".flv", ".ts"):
                print(f"  {p.name}  ({p.stat().st_size/1e9:.1f} GB)")
        print("Jobs:")
        for p in sorted(WORK_DIR.glob("*/job.json")):
            print(f"  {p.parent.name}")


if __name__ == "__main__":
    main()
