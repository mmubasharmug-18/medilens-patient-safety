import argparse
import getpass
import sys

from app.db import connect
from app.seed import ensure_database
from app.services import auth


def main():
    parser = argparse.ArgumentParser(description="Set a new password for a MEDILENS account")
    parser.add_argument("--username")
    parser.add_argument("--password", help="only for scripts; leave out to be asked safely")
    args = parser.parse_args()

    ensure_database()
    username = args.username or input("Username: ").strip()
    password = args.password
    if not password:
        password = getpass.getpass("New password (at least 8 characters): ")
        again = getpass.getpass("Repeat new password: ")
        if password != again:
            print("The two passwords do not match.")
            sys.exit(1)

    conn = connect()
    try:
        name = auth.set_password_from_terminal(conn, username, password)
    except (LookupError, ValueError) as error:
        print(f"Could not reset the password: {error}")
        sys.exit(1)
    finally:
        conn.close()
    print(f"Password changed for '{name}'. The account is unlocked and signed out everywhere. Sign in with the new password.")


if __name__ == "__main__":
    main()
