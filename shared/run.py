"""Command line and output folder shared by the project builds."""

import argparse
import re
import shutil
from contextlib import contextmanager
from datetime import datetime


def build_name(text):
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", text):
        raise argparse.ArgumentTypeError("use only lowercase letters, digits and single hyphens")
    return text


def parse_arguments(description):
    parser = argparse.ArgumentParser(description=description, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--slice", action="store_true")
    parser.add_argument("--name", type=build_name, help="recognisable name after the date and time")
    return parser.parse_args()


@contextmanager
def new_run(project, name=None):
    """Yield a staging folder; it becomes build/run-... only when the block succeeds."""
    suffix = f"-{name}" if name else ""
    run = project / "build" / f"run-{datetime.now():%Y%m%d-%H%M%S}{suffix}"
    staging = run.with_name(f".{run.name}")
    staging.mkdir(parents=True)
    try:
        yield staging
        staging.rename(run)
        print(f"Done: {run}")
    finally:
        shutil.rmtree(staging, ignore_errors=True)
