from fastapi import HTTPException

from src.pyjournal.core.exceptions import Forbidden, NotFound
import src.pyjournal.repositories.journal_repositories as repo
from sqlalchemy.ext.asyncio import AsyncSession


async def add_journal(db: AsyncSession, text: str, user_id: int):
    return await repo.insert_listings(db, text, user_id)


async def id_journal_exists(db: AsyncSession, id_journal: int, user_id: int):
    return await repo.id_exists(db, id_journal, user_id)


async def get_journal_by_id(db: AsyncSession, id_journal: int, user_id: int):
    return await repo.get_listing_by_id(db, id_journal, user_id)


async def print_journal(db: AsyncSession, user_id: int):
    return await repo.get_all_listings(db, user_id)


async def delete_journal(db: AsyncSession, id_journal: int, user_id: int):

    journal = await repo.get_listing_by_id(db, id_journal, user_id)

    if not journal:
        raise NotFound("Journal not found")

    if journal.user_id != user_id:
        raise Forbidden("Not allowed")

    return await repo.delete_listings(db, id_journal, user_id)


async def update_journal(
    db: AsyncSession, id_journal: int, new_text: str, user_id: int
):
    
    journal = await repo.get_listing_by_id(db, id_journal, user_id)
   
    if not journal:
        raise NotFound("Journal not found")

    if journal.user_id != user_id:
        raise Forbidden("Not allowed")
    
    return await repo.update_listings(db, new_text, id_journal, user_id)


async def search_journal(db: AsyncSession, text_to_search: str, user_id: int):
    return await repo.search_in_listings(db, text_to_search, user_id)
