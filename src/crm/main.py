import sys

from crm.backend import Database, Server
from crm.frontend.cli import CLI


def main():
    database = Database()
    server = Server(database)
    cli = CLI(server)
    cli.run(sys.argv)


if __name__ == "__main__":
    main()
