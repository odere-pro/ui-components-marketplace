import sys

OLDEST = (3, 11)

if sys.version_info[:2] < OLDEST:
    found = f"{sys.version_info[0]}.{sys.version_info[1]}"
    print(f"{__name__} needs Python 3.11 or newer. This python3 is {found}.", file=sys.stderr)
    raise SystemExit(2)
