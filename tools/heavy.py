"""One heavy CatLog job at a time on this Mac, across chats and worktrees.

`catlog.py export`, a site build (`catlog.py site update|build|stage`), `tools/recheck.py` and `cloudflare/publish.py`
each hold 4-8 GB; on 2026-12-16 two at once (a site build and another chat's export) swapped the 18 GB Mac to a crawl,
and the user asked for one export or site update at a time. Each takes this lock first: a file in the repository's
shared .git folder, which every worktree of the repository sees. A second job says what it waits for and waits; the lock
goes when its holder ends, however it ends. A job its holder starts (a site update runs `catlog.py export`) runs inside
the holder's hold (CATLOG_HEAVY_HELD), so it never waits for its own parent.
"""
import fcntl
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ENV = 'CATLOG_HEAVY_HELD'
_held = []  # the open lock files, kept for the life of the process


def lock_path(root):
    """The lock file in the repository's common .git folder (the same for the main checkout and every worktree), else
    in `root` itself (a copy with no git)."""
    root = Path(root)
    try:
        common = subprocess.run(['git', '-C', str(root), 'rev-parse', '--git-common-dir'], capture_output=True,
                                text=True, timeout=20).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        common = ''
    if not common:  # git refused or is missing: the folder's own .git (a worktree's names <common>/worktrees/<name>)
        dot = root / '.git'
        if dot.is_dir():
            common = str(dot)
        elif dot.is_file() and (m := re.match(r'gitdir:\s*(.+)', dot.read_text().strip())):
            common = str((root / m.group(1).strip()).resolve().parent.parent)
    base = Path(common) if common and os.path.isabs(common) else root / (common or '.')
    return (base if base.is_dir() else root) / 'catlog-heavy.lock'


def hold(what, root, stop_behind=()):
    """Wait for any other heavy CatLog job to end, then hold the lock until this process ends. `what` names this job in
    the lock file, which a waiting job prints. A holder whose line starts with one of `stop_behind` is never waited for:
    this job stops naming it (a publish behind a site build or another publish, as it always has, so that it never
    publishes a build staged while it waited; the review of 2026-12-16). A lock that cannot be written (a sandbox's
    read-only .git) leaves the job unguarded, and it says so."""
    if os.environ.get(ENV):
        return
    try:
        lock = open(lock_path(root), 'a+')
    except OSError as e:
        print(f'no one-job lock ({e.strerror}: {e.filename}): running without it (tools/heavy.py)', file=sys.stderr,
              flush=True)
        return
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        lock.seek(0)
        holder = lock.read().strip() or 'another CatLog job'
        if stop_behind and holder.startswith(tuple(stop_behind)):
            sys.exit(f'{holder} is running: wait for it to end, then run {what} again (tools/heavy.py)')
        print(f'waiting for {holder} to end: one CatLog export, site build, recheck or publish at a time '
              '(tools/heavy.py)', file=sys.stderr, flush=True)
        fcntl.flock(lock, fcntl.LOCK_EX)
    lock.seek(0)
    lock.truncate()
    lock.write(f'{what} (pid {os.getpid()}, in {Path(root).resolve()}, since {time.strftime("%Y-%m-%d %H:%M")})\n')
    lock.flush()
    os.environ[ENV] = what
    _held.append(lock)
