from sqlalchemy import select, update, delete
from sqlalchemy.exc import SQLAlchemyError

from bot.database.models import async_session, User


async def get_active_users():
    async with async_session() as session:
        result = await session.scalars(select(User).where(User.session_key != None))
        return result


async def add_user(tg_id: int):
    async with async_session() as session:
        try:
            user = await session.scalar(select(User).where(tg_id == User.tg_id))
            if not user:
                user = User(tg_id=tg_id)
                session.add(user)
                await session.commit()
                return False
            return user
        except SQLAlchemyError as e:
            await session.rollback()
            raise e


async def get_user(tg_id: int) -> User:
    async with async_session() as session:
        result = await session.scalar(select(User).where(User.tg_id == tg_id))
        return result


async def update_user_session(tg_id: int, session_key: str, count_res: int):
    async with async_session() as session:
        await session.execute(update(User).where(User.tg_id==tg_id).values(last_result_count=count_res, session_key=session_key))
        await session.commit()

async def deactivate_session(tg_id: int):
    async with async_session() as session:
        await session.execute(update(User).where(User.tg_id==tg_id).values(session_key=None))
        await session.commit()

async def update_results_count(tg_id: int, count_res: int):
    async with async_session() as session:
        await session.execute(update(User).where(User.tg_id==tg_id).values(last_result_count=count_res))
        await session.commit()


async def delete_user(tg_id: int):
    async with async_session() as session:
        await session.execute(delete(User).where(User.tg_id == tg_id))
        await session.commit()
