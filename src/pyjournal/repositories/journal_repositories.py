from datetime import datetime
from sqlalchemy import select
from ..db.data_connections import AsyncSession
from src.pyjournal.db.models import Journal


async def get_all_listings(db: AsyncSession, user_id: int) -> list[Journal]:

    statement = select(Journal).where(Journal.user_id == user_id)
    result = await db.execute(statement)
    return result.scalars().all()


async def get_listing_by_id(
    db: AsyncSession, id_journal: int, user_id: int
) -> Journal | None:

    statement = select(Journal).where(
        Journal.user_id == user_id, Journal.journal_id == id_journal
    )
    result = await db.execute(statement)
    return result.scalar_one_or_none()


async def insert_listings(db: AsyncSession, journal: str, user_id: int) -> Journal:

    journal = Journal(journal=journal, user_id=user_id)

    db.add(journal)
    await db.commit()
    await db.refresh(journal)
    return journal


async def id_exists(db: AsyncSession, choice_id: int, user_id: int) -> bool:

    result = await get_listing_by_id(db, choice_id, user_id)
    return result is not None


async def delete_listings(
    db: AsyncSession, choice_id: int, user_id: int
) -> Journal | None:

    journal_to_delete = await get_listing_by_id(db, choice_id, user_id)

    if journal_to_delete is None:
        return None
    
    await db.delete(journal_to_delete)
    await db.commit()

    return journal_to_delete


async def update_listings(
    db: AsyncSession, journal: str, choice_id: int, user_id: int
) -> Journal | None:

    journal_to_update = await get_listing_by_id(db, choice_id, user_id)

    if journal_to_update is None:
        return None

    journal_to_update.journal = journal
    journal_to_update.journal_timestamp = datetime.now()

    await db.commit()
    await db.refresh(journal_to_update)

    return journal_to_update


async def search_in_listings(
    db: AsyncSession, search_text: str, user_id: int
) -> list[Journal]:

    statement = select(Journal).where(
        Journal.journal.ilike(f"%{search_text}%"), Journal.user_id == user_id
    )

    result = await db.execute(statement)

    return result.scalars().all()
