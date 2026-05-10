"""Тесты содержимого и отображения данных приложения news."""
import pytest
from django.urls import reverse
from django.conf import settings

from news.forms import CommentForm


@pytest.mark.django_db
def test_news_count_on_home_page(multiple_news, client):
    """Количество новостей на главной странице не более 10."""
    url = reverse('news:home')
    response = client.get(url)
    object_list = response.context['object_list']
    assert len(object_list) == settings.NEWS_COUNT_ON_HOME_PAGE


@pytest.mark.django_db
def test_news_order_on_home_page(multiple_news, client):
    """Новости отсортированы от самой свежей к самой старой."""
    url = reverse('news:home')
    response = client.get(url)
    object_list = list(response.context['object_list'])

    # Проверяем, что новости отсортированы в правильном порядке
    for i in range(len(object_list) - 1):
        assert object_list[i].date >= object_list[i + 1].date


@pytest.mark.django_db
def test_comments_order_on_detail_page(multiple_comments, client, news):
    """Комментарии отсортированы в хронологическом порядке."""
    url = reverse('news:detail', args=(news.pk,))
    response = client.get(url)

    # Получаем комментарии из контекста
    news_object = response.context['object']
    comments = news_object.comment_set.all()

    # Проверяем, что комментарии отсортированы от старых к новым
    comment_list = list(comments)
    for i in range(len(comment_list) - 1):
        assert comment_list[i].created <= comment_list[i + 1].created


@pytest.mark.django_db
def test_comment_form_not_available_for_anonymous_user(client, news):
    """Формы комментария недоступна анонимному пользователю."""
    url = reverse('news:detail', args=(news.pk,))
    response = client.get(url)

    assert 'form' not in response.context


@pytest.mark.django_db
def test_comment_form_available_for_authenticated_user(author_client, news):
    """Форма комментария доступна авторизованному пользователю."""
    url = reverse('news:detail', args=(news.pk,))
    response = author_client.get(url)

    assert 'form' in response.context
    assert isinstance(response.context['form'], CommentForm)
