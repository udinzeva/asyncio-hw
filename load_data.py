import asyncio
import math
import aiohttp
from sqlalchemy.dialects.postgresql import insert
from models import SwapiPeople, engine
import ssl
import certifi
from pprint import pprint


async def get_page(session, page, ssl_context):
    url = f'https://swapi.dev/api/people/?page={page}'

    async with session.get(url, ssl=ssl_context) as response:
        response.raise_for_status()
        return await response.json()


async def get_name(session, url, ssl_context):

    async with session.get(url, ssl=ssl_context) as response:
        response.raise_for_status()
        data = await response.json()

        if '/starships/' in url:
            return data['starship_class']

        return data.get('name') or data['title']


async def get_names(session, paths, ssl_context):
    tasks = []

    for path in paths:
        tasks.append(get_name(session, path, ssl_context))

    names = await asyncio.gather(*tasks)

    return ', '.join(names)


def collect_paths(people):
    paths = set()

    for person in people:
        if person['homeworld']:
            paths.add(person['homeworld'])

        paths.update(person['starships'])
        paths.update(person['vehicles'])
        paths.update(person['films'])
        paths.update(person['species'])

    return paths


async def load_names(session, paths, ssl_context):
    paths = sorted(paths)
    resource_names = {}

    for i in range(0, len(paths), 10):
        batch = paths[i:i+10]

        tasks = []

        for path in batch:
            tasks.append(get_name(session, path, ssl_context))

        names = await asyncio.gather(*tasks)

        resource_names.update(zip(batch, names))

        print(f'Загружено названий: {len(resource_names)}')

    return resource_names


def prepare_person(person, resource_names):
    data = person.copy()

    data['id'] = (person['url'].rstrip('/').split('/')[-1])

    data['homeworld'] = resource_names.get(person['homeworld'], '')

    for field in ['films', 'starships', 'vehicles']:
        names = []

        for path in person[field]:
            names.append(resource_names[path])

        data[field] = ', '.join(names)

    return data


async def save_people(people):
    table = SwapiPeople.__table__

    rows = []

    for person in people:
        row = {}

        for column in table.columns:
            row[column.name] = person[column.name]

        rows.append(row)

    statement = insert(table).on_conflict_do_nothing(
        index_elements=['id']
    )

    async with engine.begin() as connection:
        await connection.execute(statement, rows)


async def main():
    timeout = aiohttp.ClientTimeout(total=60)
    ssl_context = ssl.create_default_context(cafile=certifi.where())

    async with aiohttp.ClientSession(timeout=timeout) as session:
        first_page = await get_page(session, 1, ssl_context)

        people = first_page['results']

        total_pages = math.ceil(first_page['count'] / len(people))

        tasks = []

        for page in range(2, total_pages + 1):
            tasks.append(get_page(session, page, ssl_context))

        pages = await asyncio.gather(*tasks)

        for page in pages:
            people.extend(page['results'])

        print(f'Всего персонажей: {len(people)}')

        person = people[0]

        planet = await get_name(
            session, person['homeworld'], ssl_context
        )

        starships = await get_names(
            session, person['starships'], ssl_context
        )

        paths = collect_paths(people)

        resource_names = await load_names(
            session, paths, ssl_context
        )

        prepared_people = []

        for person in people:
            prepared_people.append(
                prepare_person(person, resource_names)
            )

        pprint(prepared_people[0])
        print(f'Готово к сохранению: {len(prepared_people)}')
        print(f'Всего загружено названий: {len(resource_names)}')

    await save_people(prepared_people)
    await engine.dispose()

    print('Сохранение данных завершено!')

asyncio.run(main())