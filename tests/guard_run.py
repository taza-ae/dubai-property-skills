"""Run one skill script with a Python audit hook that refuses network access, writing files,
deleting or renaming files and starting processes. Used by run_questions.py, so every one of the
40 test answers also proves the script stays local and read-only.

  python3 tests/guard_run.py skills/dubai-rent-increase/scripts/rent_increase.py check --current 1 --index 2
"""
import os
import runpy
import sys

BLOCK = ("socket.", "urllib.", "http.", "ftplib.", "smtplib.", "subprocess.", "os.system", "os.exec", "os.spawn",
         "os.posix_spawn", "os.fork", "os.remove", "os.unlink", "os.rename", "os.rmdir", "os.mkdir", "os.truncate",
         "shutil.", "os.chmod", "os.symlink", "os.link")


def hook(event, args):
    if event.startswith(BLOCK):
        raise RuntimeError("blocked by test guard: %s" % event)
    if event == "open":
        mode, flags = args[1], args[2]
        if isinstance(mode, str) and any(c in mode for c in "wax+"):
            raise RuntimeError("blocked by test guard: open for writing %s" % (args[0],))
        if isinstance(flags, int) and flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_TRUNC):
            raise RuntimeError("blocked by test guard: open for writing %s" % (args[0],))


def main():
    script = os.path.abspath(sys.argv[1])
    sys.argv = [script] + sys.argv[2:]
    sys.path.insert(0, os.path.dirname(script))
    sys.addaudithook(hook)
    runpy.run_path(script, run_name="__main__")


if __name__ == "__main__":
    main()
