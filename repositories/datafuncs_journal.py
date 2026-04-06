from datetime import datetime
from sqlalchemy import select
from .data_connections import AsyncSession
from models import Journal


async def get_all_listings(db: AsyncSession) -> list[Journal]:
    result = await db.execute(select(Journal))
    return result.scalars().all()


async def get_listing_by_id(db: AsyncSession, id_journal: int) -> Journal | None:

    result = await db.get(
        Journal, id_journal
    )  # db.get() → when we have ID (primary key)
    return result


async def insert_listings(db: AsyncSession, journal: str) -> Journal:

    journal = Journal(journal=journal)

    db.add(journal)
    await db.commit()
    await db.refresh(journal)
    return journal


async def id_exists(db: AsyncSession, choice_id: int) -> bool:

    result = await db.get(Journal, choice_id)
    return result is not None


async def delete_listings(db: AsyncSession, choice_id: int) -> Journal | None:
    
    journal_to_delete = await db.get(Journal, choice_id)
    
    if journal_to_delete is None:
        return False
    
    await db.delete(journal_to_delete)
    await db.commit()
    
    return journal_to_delete

async def update_listings(db: AsyncSession, journal:str,  choice_id: int) -> Journal | None:
    
    journal_to_update = await db.get(Journal, choice_id)
    
    if journal_to_update is None:
        return False
    
    journal_to_update.journal = journal
    journal_to_update.journal_timestamp = datetime.now()
    
    await db.commit()
    await db.refresh(journal_to_update)
    
    return journal_to_update



async def search_in_listings(db: AsyncSession, search_text:str) -> list[Journal]:
    
    statement = select(Journal).where(Journal.journal.ilike(f"%{search_text}%"))
    
    result = await db.execute(statement)

    return result.scalars().all()
