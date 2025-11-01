import pytest
from sqlalchemy import select
from model import Product, User

@pytest.mark.anyio
async def test_get_nickname(client, db_session):
    id = 1
    nickname='123'
    email='12345@mail.ru'
    password='12345678'
    group='USER'
    db_session.add(
        User(
            id=id,
            nickname=nickname,
            email=email,
            password=password,
            group=group
        )
    )
    await db_session.commit()
    response = await client.get(f'/get_nickname_with_id/{id}')
    assert response.status_code == 200
    data = response.json()
    assert data == nickname
    response = await client.get(f'/get_nickname_with_id/{0}')
    assert response.status_code == 404