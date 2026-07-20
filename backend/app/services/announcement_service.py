from sqlalchemy.orm import Session
from app.logger import logger
from app.database.models import Announcement
from app.schemas.schemas import AnnouncementResponse,AnnouncementCreate,AnnouncementCreateResponse

def get_announcements(db: Session):
    announcements = (db.query(Announcement).order_by(Announcement.created_at.desc()).all())
    return [

        AnnouncementResponse(
            announcement_id=announcement.announcement_id,
            title=announcement.title,
            description=announcement.description,
            created_at=announcement.created_at
        )

        for announcement in announcements

    ]

def create_announcement(
    db: Session,
    created_at: AnnouncementCreate
):
    logger.info(
    "Creating a new announcement"
)
    new_announcement = Announcement(
        title=created_at.title,
        description=created_at.description,
        created_at=created_at.created_at
    )

    try:
        db.add(new_announcement)
        db.commit()
        logger.info("Announcement created successfully")
        db.refresh(new_announcement)

    except Exception:
        db.rollback()
        raise

    return AnnouncementCreateResponse(
        announcement_id=
        new_announcement.announcement_id,
        title=new_announcement.title,
        description=new_announcement.description,
        created_at=
        new_announcement.created_at,
    )