from sqlalchemy.orm import DeclarativeBase, MappedColumn, mapped_column
from sqlalchemy import Integer
import datetime


class Base(DeclarativeBase):
    pass


# # Re-export all models here so Alembic autogenerate can discover them
# from app.db.models.user import User  # noqa: F401, E402
# from app.db.models.artist import Artist  # noqa: F401, E402
# from app.db.models.track import Track  # noqa: F401, E402
# from app.db.models.listening_snapshot import ListeningSnapshot, SnapshotTrack  # noqa: F401, E402
# from app.db.models.recommendation import Recommendation  # noqa: F401, E402
# from app.db.models.insight import Insight  # noqa: F401, E402
