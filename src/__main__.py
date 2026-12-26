import sys

from src.brief import main as brief_main


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if args and args[0] == "brief":
        args = args[1:]
    return brief_main(args)


if __name__ == "__main__":
    raise SystemExit(main())