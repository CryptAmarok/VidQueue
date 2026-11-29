import ctypes
import os
import sys

from vidqueue.cli import parse_arguments
from vidqueue.modes import (
    analyze_mode,
    analyze_queue_mode,
    list_mode,
    resume_mode,
    run_mode,
)
from vidqueue.utils import get_target_files, validate_environment


def main() -> int:
    """Entry point of the application. Returns exit code."""
    args = parse_arguments()

    if args.mode != 'resume':
        if validate_environment(args):
            return 1

        largest_files = get_target_files(args.input_path, args.select)

    match args.mode:

        case 'run':
            return run_mode(args, largest_files)
        case 'list':
            return list_mode(largest_files)
        case 'analyze':
            return analyze_mode(args)
        case 'analyze-queue':
            return analyze_queue_mode(args)
        case 'resume':
            return resume_mode()
    return 0


if __name__ == '__main__':
    if os.name == 'nt':  # Windows:
        # Enable Virtual Terminal Processing to support ANSI
        kernel32 = ctypes.windll.kernel32
        kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
    sys.exit(main())
