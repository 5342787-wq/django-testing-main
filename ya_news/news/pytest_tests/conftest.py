"""Фикстуры для тестирования приложения news."""
import pytest
from datetime import datetime, timedelta
from django.test.client import Client

from news.models import News, Comment


@pytest.fixture
def author(django_user_model):
    """Фикстура для создания автора комментария."""
    return django_user_model.objects.create(username='Автор')


@pytest.fixture
def not_author(django_user_model):
    """Фикстура для создания другого пользователя."""
    return django_user_model.objects.create(username='Не автор')


@pytest.fixture
def author_client(author):
    """Клиент с авторизованным пользователем (автором)."""
    client = Client()
    client.force_login(author)
    return client


@pytest.fixture
def not_author_client(not_author):
    """Клиент с авторизованным пользователем (не автором)."""
    client = Client()
    client.force_login(not_author)
    return client


@pytest.fixture
def news(db):
    """Фикстура для создания новости."""
    return News.objects.create(
        title='Заголовок новости',
        text='Текст новости',
        date=datetime.today()
    )


@pytest.fixture
def multiple_news(db):
    """Фикстура для создания 11 новостей
    (больше, чем NEWS_COUNT_ON_HOME_PAGE).
    """
    news_list = []
    for i in range(11):
        news_list.append(News.objects.create(
            title=f'Новость {i + 1}',
            text=f'Текст новости {i + 1}',
            date=datetime.today() - timedelta(days=i)
        ))
    return news_list


@pytest.fixture
def comment(db, author, news):
    """Фикстура для создания комментария."""
    return Comment.objects.create(
        news=news,
        author=author,
        text='Текст комментария'
    )


@pytest.fixture
def multiple_comments(db, author, not_author, news):
    """Фикстура для создания нескольких комментариев с разными авторами."""
    comments = []
    # Создаём старый комментарий от автора
    comment1 = Comment.objects.create(
        news=news,
        author=author,
        text='Старый комментарий'
    )
    comments.append(comment1)

    # Создаём новый комментарий от другого пользователя
    comment2 = Comment.objects.create(
        news=news,
        author=not_author,
        text='Новый комментарий'
    )
    comments.append(comment2)

    return comments


@pytest.fixture
def form_data():
    """Фикстура с данными формы комментария."""
    return {'text': 'Новый комментарий'}


@pytest.fixture
def form_data_with_bad_word():
    """Фикстура с данными формы комментария, содержащей запрещённое слово."""
    return {'text': 'Это редиска!'}
