"""filecheck record FOLDER LIST   save the fingerprints
filecheck verify FOLDER LIST   compare the folder with the saved ones"""

import argparse
import json
from pathlib import Path

from filecheck import compare, record


def main(args=None):
    parser = argparse.ArgumentParser(prog="filecheck")
    parser.add_argument("action", choices=["record", "verify"])
    parser.add_argument("folder", type=Path)
    parser.add_argument("list", type=Path, help="keep this file outside the folder")
    options = parser.parse_args(args)

    try:
        now = record(options.folder)
        if options.action == "record":
            options.list.write_text(json.dumps(now, indent=2), encoding="utf-8")
            print(f"Recorded {len(now)} files")
            return 0
        problems = compare(json.loads(options.list.read_text(encoding="utf-8")), now)
    except (OSError, ValueError) as error:
        print(f"ERROR {error}")
        return 2

    print("\n".join(problems) or f"OK, {len(now)} files are unchanged")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
