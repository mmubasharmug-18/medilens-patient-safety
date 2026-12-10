import argparse
import getpass
import sys

from app.db import connect
from app.seed import ensure_database
from app.services import auth


def main():
    parser = argparse.ArgumentParser(description="Create an admin account for MEDILENS")
    parser.add_argument("--username")
    parser.add_argument("--name")
    parser.add_argument("--password", help="only for scripts; leave out to be asked safely")
    args = parser.parse_args()

    ensure_database()
    username = args.username or input("Admin username: ").strip()
    name = args.name or input("Full name: ").strip()
    password = args.password
    if not password:
        password = getpass.getpass("Password (at least 8 characters): ")
        again = getpass.getpass("Repeat password: ")
        if password != again:
            print("The two passwords do not match.")
            sys.exit(1)

    conn = connect()
    try:
        auth.create_user(conn, username, name, password, role="admin")
    except ValueError as error:
        print(f"Could not create the admin: {error}")
        sys.exit(1)
    finally:
        conn.close()
    print(f"Admin '{username}' created. Open the app and sign in.")


if __name__ == "__main__":
    main()
