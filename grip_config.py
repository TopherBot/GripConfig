#!/usr/bin/env python3
"""GripConfig – tiny live‑reload JSON profile manager.

Usage:
  python grip_config.py --init <file>      # creates a starter profile
  python grip_config.py --watch <file>     # watches and prints changes
  python grip_config.py --help              # shows help
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path

# Optional: watchdog provides efficient file watching. Fallback to polling if missing.
try:
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler
    _WATCHDOG_AVAILABLE = True
except ImportError:  # pragma: no cover
    _WATCHDOG_AVAILABLE = False


class GripProfile:
    """Encapsulates a JSON grip‑strength profile with live‑reload support.

    Parameters
    ----------
    path : str or Path
        Path to the JSON file.
    """

    def __init__(self, path):
        self.path = Path(path)
        self._last_mtime = None
        self.current = {}
        self._load()

    def _load(self):
        if not self.path.is_file():
            raise FileNotFoundError(f"Profile file not found: {self.path}")
        try:
            with self.path.open('r', encoding='utf-8') as f:
                self.current = json.load(f)
            self._last_mtime = self.path.stat().st_mtime
        except json.JSONDecodeError as exc:
            print(f"[GripConfig] JSON error in {self.path}: {exc}", file=sys.stderr)

    def update_if_needed(self):
        """Reload the profile if the underlying file changed.
        Returns True when a reload happened.
        """
        try:
            mtime = self.path.stat().st_mtime
        except FileNotFoundError:
            return False
        if self._last_mtime is None or mtime > self._last_mtime:
            self._load()
            return True
        return False


def _create_default(path: Path):
    default = {
        "profile_name": "default",
        "grip_strength": {
            "thumb": 0.8,
            "index": 0.9,
            "middle": 0.9,
            "ring": 0.85,
            "pinky": 0.75
        },
        "key_mapping": {
            "A": "thumb",
            "S": "index",
            "D": "middle",
            "F": "ring",
            "G": "pinky"
        }
    }
    with path.open('w', encoding='utf-8') as f:
        json.dump(default, f, indent=4)
    print(f"Created default profile at {path}")


def _watch_file(path: Path):
    profile = GripProfile(path)
    print(f"[GripConfig] Watching {path} – press Ctrl+C to stop")
    if _WATCHDOG_AVAILABLE:
        class Handler(FileSystemEventHandler):
            def on_modified(self, event):
                if Path(event.src_path) == path:
                    if profile.update_if_needed():
                        print("\n--- Profile reloaded ---")
                        print(json.dumps(profile.current, indent=4))
        observer = Observer()
        observer.schedule(Handler(), str(path.parent), recursive=False)
        observer.start()
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            observer.stop()
        observer.join()
    else:
        # Simple polling fallback
        try:
            while True:
                if profile.update_if_needed():
                    print("\n--- Profile reloaded ---")
                    print(json.dumps(profile.current, indent=4))
                time.sleep(0.5)
        except KeyboardInterrupt:
            pass


def main():
    parser = argparse.ArgumentParser(description="GripConfig – tiny live‑reload JSON profile manager")
    parser.add_argument('--init', metavar='FILE', help='Create a starter profile at FILE')
    parser.add_argument('--watch', metavar='FILE', help='Watch FILE for changes and print updates')
    args = parser.parse_args()

    if args.init:
        p = Path(args.init)
        if p.exists():
            print(f"File {p} already exists – aborting.")
            sys.exit(1)
        _create_default(p)
        sys.exit(0)
    elif args.watch:
        p = Path(args.watch)
        if not p.is_file():
            print(f"Profile file {p} does not exist.", file=sys.stderr)
            sys.exit(1)
        _watch_file(p)
    else:
        parser.print_help()
        sys.exit(0)

if __name__ == "__main__":
    main()
