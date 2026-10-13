from sqlmodel import Session, select
from app.users.models import User


def find_all_users(session: Session):
    return session.exec(select(User).limit(20)).all()
