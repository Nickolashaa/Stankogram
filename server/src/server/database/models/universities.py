from sqlalchemy.orm import Mapped, mapped_column

from ..connection import Base


class UniversityGroup(Base):
    __tablename__ = "university_groups"

    title: Mapped[str] = mapped_column(unique=True)
