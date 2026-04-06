import repositories.datafuncs_journal as repo
from sqlalchemy.ext.asyncio import AsyncSession


async def add_journal(db: AsyncSession, text: str):
    return await repo.insert_listings(db, text)


async def id_journal_exists(db: AsyncSession, id_journal: int):
    return await repo.id_exists(db, id_journal)


async def get_journal_by_id(db: AsyncSession, id_journal: int):
    return await repo.get_listing_by_id(db, id_journal)


async def print_journal(db: AsyncSession,):
    return await repo.get_all_listings(db)


async def delete_journal(db: AsyncSession, id_journal: int):
    return await repo.delete_listings(db, id_journal)


async def update_journal(db: AsyncSession, id_journal: int, new_text: str):
    return await repo.update_listings(db, new_text, id_journal)

async def search_journal(db: AsyncSession, text_to_search: str):
    return await repo.search_in_listings(db, text_to_search)