import asyncio

from models import Base, engine


async def migrate():
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    await engine.dispose()

    print('Таблица успешно создана!')

if __name__ == '__main__':
    asyncio.run(migrate())