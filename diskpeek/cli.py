# -------------------------------
# Directory Size Analyzer Script
# Author: @tanvirmahfuz22
# Version: 1.2
# -------------------------------
import argparse
import os
import sys

RESET = "\033[0m"
CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"


def human_readable(size, decimal_places=2):
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size < 1024:
            return f"{size:.{decimal_places}f} {unit}"
        size /= 1024
    return f"{size:.{decimal_places}f} PB"


def scan(path, skip, unreadable):
    """Return (total size, items) for a folder.

    Each item is (name, size, children); children is None for files.
    Symlinks are listed but never followed.
    """
    items = []
    try:
        with os.scandir(path) as entries:
            for entry in entries:
                try:
                    if entry.is_dir(follow_symlinks=False):
                        if entry.name in skip:
                            continue
                        size, children = scan(entry.path, skip, unreadable)
                    else:
                        size = entry.stat(follow_symlinks=False).st_size
                        children = None
                except OSError:
                    unreadable.append(entry.path)
                    continue
                items.append((entry.name, size, children))
    except OSError:
        unreadable.append(path)
    return sum(item[1] for item in items), items


def print_items(items, depth, sort, top, level=1):
    """Print items down to `depth` levels (None = no limit)."""
    indent = "  " * level
    if sort == "name":
        items = sorted(items, key=lambda item: item[0].lower())
    else:
        items = sorted(items, key=lambda item: (-item[1], item[0].lower()))
    shown = items if top is None else items[:top]
    for name, size, children in shown:
        if children is None:
            label = f"{GREEN}File: {name}{RESET}"
        else:
            label = f"{CYAN}Directory: {name}{RESET}"
        print(f"{indent}{label} | {YELLOW}Size: {human_readable(size)}{RESET}")
        if children and (depth is None or level < depth):
            print_items(children, depth, sort, top, level + 1)
    hidden = items[len(shown):]
    if hidden:
        size = human_readable(sum(item[1] for item in hidden))
        print(f"{indent}... {len(hidden)} more | {YELLOW}Size: {size}{RESET}")


def positive_int(text):
    try:
        value = int(text)
    except ValueError:
        value = 0
    if value < 1:
        raise argparse.ArgumentTypeError(f"must be a whole number, 1 or more: {text}")
    return value


def main():
    parser = argparse.ArgumentParser(
        prog="diskpeek",
        description="Show what is using space in a folder.",
    )
    parser.add_argument("directory", nargs="?", default=".",
                        help="folder to check (default: current folder)")
    parser.add_argument("skip_names", nargs="*", metavar="skip",
                        help="folder names to leave out (same as --skip)")
    levels = parser.add_mutually_exclusive_group()
    levels.add_argument("-n", "--nested", action="store_true",
                        help="show everything inside every subfolder too")
    levels.add_argument("-d", "--depth", type=positive_int, default=1, metavar="N",
                        help="show N levels of folders (default: 1)")
    parser.add_argument("-s", "--sort", choices=["size", "name"], default="size",
                        help="order of items (default: size, biggest first)")
    parser.add_argument("-t", "--top", type=positive_int, metavar="N",
                        help="show only the first N items in each folder")
    parser.add_argument("--skip", action="append", default=[], metavar="NAMES",
                        help="folder names to leave out, separated by commas, "
                             "e.g. --skip .git,node_modules")
    args = parser.parse_intermixed_args()

    directory = os.path.abspath(args.directory)
    if not os.path.isdir(directory):
        print(f"diskpeek: not a folder: {args.directory}", file=sys.stderr)
        return 1

    skip = set(args.skip_names)
    for names in args.skip:
        skip.update(name.strip() for name in names.split(",") if name.strip())
    unreadable = []
    total, items = scan(directory, skip, unreadable)
    try:
        print(f"{CYAN}Directory: {directory}{RESET} | {YELLOW}Size: {human_readable(total)}{RESET}")
        print_items(items, None if args.nested else args.depth, args.sort, args.top)
        sys.stdout.flush()
    except BrokenPipeError:
        # Output was closed early, e.g. by `| head`
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
    if unreadable:
        print(f"Could not read {len(unreadable)} item(s), so sizes may be too low.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
