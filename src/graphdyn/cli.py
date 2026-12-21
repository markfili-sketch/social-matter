"""Command line for scenario files."""

import argparse
import dataclasses
import json
import os
import sys
from pathlib import Path

from .engine import simulate
from .registry import NETWORKS, RULES
from .replay import replay
from .runner import STEPS, preflight, prepare, save, stream
from .scenario import load


def main(argv=None, prog="graphdyn", modules=()) -> int:
    parser = argparse.ArgumentParser(prog=prog, description="Simulate how states spread on networks.")
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run", help="run a scenario file and save the results")
    run.add_argument("scenario", type=Path)
    run.add_argument("--out", type=Path, help="folder for the results (default: build/<file name>)")
    run.add_argument("--workers", type=int, default=os.cpu_count() or 1)
    check = commands.add_parser("check", help="check scenario files without running them")
    check.add_argument("scenario", type=Path, nargs="+")
    trace = commands.add_parser("trace", help="print one run step by step, as JSON")
    trace.add_argument("scenario", type=Path)
    trace.add_argument("--run", type=int, default=0)
    trace.add_argument("--point", type=int, default=0, help="number of the tested setting")
    again = commands.add_parser("replay", help="repeat a run saved by the browser simulator")
    again.add_argument("file", type=Path)
    commands.add_parser("list", help="list rules, networks and their settings")
    args = parser.parse_args(argv)
    try:
        return globals()[f"_{args.command}"](args, modules)
    except (ValueError, OSError, RuntimeError) as error:
        print(f"{prog}: {error}", file=sys.stderr)
        return 2


def _run(args, modules) -> int:
    if args.workers < 1:
        raise ValueError("--workers must be 1 or more")
    output = args.out or Path("build") / args.scenario.stem
    tables = save(args.scenario, output, args.workers, modules)
    name = "loop_summary" if "loop_summary" in tables else "summary"
    print(tables[name].drop(columns="point").round(3).to_string(index=False))
    print(f"\nSaved in {output}")
    return 0


def _check(args, modules) -> int:
    for path in args.scenario:
        scenario = load(path)
        preflight(scenario)
        points = len(scenario.points())
        print(f"{path}: correct, {points} settings, {points * scenario.runs} runs")
    return 0


def _trace(args, modules) -> int:
    scenario = load(args.scenario)
    points = scenario.points()
    if not 0 <= args.point < len(points) or args.run < 0:
        raise ValueError(f"--point goes from 0 to {len(points) - 1}, --run from 0")
    network, rule, seedings, _ = prepare(scenario, scenario.plan(points[args.point]), args.run)
    result = simulate(network, rule, seedings, max_steps=scenario.max_steps,
                      rng=stream(scenario, args.run, STEPS))
    print(json.dumps({"setting": points[args.point], "stop": result.stop, "period": result.period,
                      "steps": [{name: int((row == s).sum()) for s, name in enumerate(rule.states)}
                                for row in result.states]}, indent=1))
    return 0


def _replay(args, modules) -> int:
    for name, steps in replay(json.loads(args.file.read_text(encoding="utf-8"))):
        print(f"{name}: {steps} steps, identical")
    return 0


def _list(args, modules) -> int:
    for title, registry in (("Rules", RULES), ("Networks", NETWORKS)):
        print(title)
        for name, cls in sorted(registry.items()):
            settings = ", ".join(
                f.name if f.default is dataclasses.MISSING else f"{f.name}={f.default!r}"
                for f in dataclasses.fields(cls))
            print(f"  {name}: {settings}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
