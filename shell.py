import os
import shlex
import subprocess
import sys


def main():
    interactive = sys.stdin.isatty()
    status = 0

    while True:
        try:
            line = input("$ " if interactive else "")
        except EOFError:
            if interactive:
                print()
            return status
        except KeyboardInterrupt:
            print()
            status = 130
            continue

        try:
            args = shlex.split(line)
        except ValueError as error:
            print(f"shell: {error}", file=sys.stderr)
            status = 2
            continue

        if not args:
            continue

        if args[0] == "exit":
            if len(args) > 2:
                print("exit: too many arguments", file=sys.stderr)
                status = 2
                continue
            if len(args) == 2:
                try:
                    return int(args[1]) % 256
                except ValueError:
                    print("exit: numeric argument required", file=sys.stderr)
                    status = 2
                    continue
            return status

        if args[0] == "cd":
            if len(args) > 2:
                print("cd: too many arguments", file=sys.stderr)
                status = 2
                continue
            target = args[1] if len(args) == 2 else os.environ.get("HOME")
            if not target:
                print("cd: HOME not set", file=sys.stderr)
                status = 1
                continue
            try:
                os.chdir(os.path.expanduser(target))
                status = 0
            except OSError as error:
                print(f"cd: {error}", file=sys.stderr)
                status = 1
            continue

        try:
            result = subprocess.run(args, check=False)
            status = result.returncode
            if status < 0:
                status = 128 - status
        except FileNotFoundError:
            print(f"{args[0]}: command not found", file=sys.stderr)
            status = 127
        except OSError as error:
            print(f"{args[0]}: {error}", file=sys.stderr)
            status = 126
        except KeyboardInterrupt:
            print()
            status = 130


if __name__ == "__main__":
    sys.exit(main())
