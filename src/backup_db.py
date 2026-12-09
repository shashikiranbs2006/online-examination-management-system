"""Create and restore consistent SQLite backups for the OEMS database.

Usage (from the src directory):
    python backup_db.py backup [backup-file]
    python backup_db.py restore <backup-file>

A restore first creates a timestamped copy of the current database.
"""
import argparse
import os
import shutil
import sqlite3
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "oems.db")
BACKUP_DIR = os.path.join(BASE_DIR, "backups")


def integrity_ok(path):
    with sqlite3.connect(path) as connection:
        result = connection.execute("PRAGMA integrity_check").fetchone()[0]
    return result == "ok"


def backup(destination=None):
    os.makedirs(BACKUP_DIR, exist_ok=True)
    if destination is None:
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        destination = os.path.join(BACKUP_DIR, f"oems_{stamp}.db")
    destination = os.path.abspath(destination)
    if os.path.abspath(DATABASE) == destination:
        raise ValueError("Backup destination cannot be the live database.")
    if not os.path.exists(DATABASE):
        raise FileNotFoundError(f"Database not found: {DATABASE}")

    with sqlite3.connect(DATABASE) as source, sqlite3.connect(destination) as target:
        source.backup(target)
    if not integrity_ok(destination):
        os.remove(destination)
        raise sqlite3.DatabaseError("Backup failed its integrity check.")
    return destination


def restore(source_path):
    source_path = os.path.abspath(source_path)
    if not os.path.isfile(source_path):
        raise FileNotFoundError(f"Backup file not found: {source_path}")
    if not integrity_ok(source_path):
        raise sqlite3.DatabaseError("The selected backup failed its integrity check.")
    if os.path.abspath(DATABASE) == source_path:
        raise ValueError("Restore source cannot be the live database.")

    os.makedirs(BASE_DIR, exist_ok=True)
    if os.path.exists(DATABASE):
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safety_copy = f"{DATABASE}.before_restore_{stamp}"
        shutil.copy2(DATABASE, safety_copy)
    else:
        safety_copy = None

    with sqlite3.connect(source_path) as source, sqlite3.connect(DATABASE) as target:
        source.backup(target)
    if not integrity_ok(DATABASE):
        raise sqlite3.DatabaseError("Restored database failed its integrity check.")
    return safety_copy


def main():
    parser = argparse.ArgumentParser(description="Back up or restore the OEMS SQLite database.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    backup_parser = subparsers.add_parser("backup", help="Create a consistent database backup")
    backup_parser.add_argument("destination", nargs="?", help="Optional output .db path")
    restore_parser = subparsers.add_parser("restore", help="Restore from a verified backup")
    restore_parser.add_argument("source", help="Path to the backup .db file")
    args = parser.parse_args()

    if args.command == "backup":
        print(f"Backup created: {backup(args.destination)}")
    else:
        safety_copy = restore(args.source)
        if safety_copy:
            print(f"Previous database preserved at: {safety_copy}")
        print("Database restored successfully.")


if __name__ == "__main__":
    main()
