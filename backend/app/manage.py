"""사용자 등록 명령.

예: python -m app.manage create-user kim --role manager
비밀번호는 명령 기록에 남지 않도록 인자로 받지 않는다.
"""

import argparse
import getpass
import sys

from app import services
from app.config import DATABASE_URL
from app.db import build_engine, build_session_factory
from app.models import Base, Role


def main() -> int:
    parser = argparse.ArgumentParser(prog="app.manage")
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("create-user", help="사용자를 등록한다")
    create.add_argument("username")
    create.add_argument("--role", choices=[role.value for role in Role], default=Role.MEMBER.value)
    args = parser.parse_args()

    password = getpass.getpass("비밀번호: ") if sys.stdin.isatty() else sys.stdin.readline().strip()

    engine = build_engine(DATABASE_URL)
    Base.metadata.create_all(engine)
    with build_session_factory(engine)() as db:
        try:
            services.create_user(db, args.username, password, Role(args.role))
        except services.DomainError as error:
            print(error, file=sys.stderr)
            return 1
    print(f"{args.username} 사용자를 등록했습니다")
    return 0


if __name__ == "__main__":
    sys.exit(main())
