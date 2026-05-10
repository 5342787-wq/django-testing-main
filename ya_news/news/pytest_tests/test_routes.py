"""Тесты маршрутизации и доступа к страницам приложения news."""
import pytest
from http import HTTPStatus
from django.urls import reverse
from pytest_django.asserts import assertRedirects


@pytest.mark.django_db
def test_home_availability_for_anonymous_user(client):
    """Главная страница доступна анонимному пользователю."""
    url = reverse('news:home')
    response = client.get(url)
    assert response.status_code == HTTPStatus.OK


@pytest.mark.django_db
def test_news_detail_availability_for_anonymous_user(client, news):
    """Страница отдельной новости доступна анонимному пользователю."""
    url = reverse('news:detail', args=(news.pk,))
    response = client.get(url)
    assert response.status_code == HTTPStatus.OK


@pytest.mark.django_db
def test_comment_edit_delete_available_for_author(author_client, comment):
    """Страницы редактирования и удаления комментария доступны автору."""
    edit_url = reverse('news:edit', args=(comment.pk,))
    delete_url = reverse('news:delete', args=(comment.pk,))

    response_edit = author_client.get(edit_url)
    response_delete = author_client.get(delete_url)

    assert response_edit.status_code == HTTPStatus.OK
    assert response_delete.status_code == HTTPStatus.OK


@pytest.mark.django_db
def test_comment_edit_delete_redirect_anonymous_user(client, comment):
    """Анонимный пользователь перенаправляется на страницу авторизации."""
    edit_url = reverse('news:edit', args=(comment.pk,))
    delete_url = reverse('news:delete', args=(comment.pk,))
    login_url = reverse('users:login')

    response_edit = client.get(edit_url)
    response_delete = client.get(delete_url)

    expected_url_edit = f'{login_url}?next={edit_url}'
    expected_url_delete = f'{login_url}?next={delete_url}'

    assertRedirects(response_edit, expected_url_edit)
    assertRedirects(response_delete, expected_url_delete)


@pytest.mark.django_db
def test_comment_edit_delete_forbidden_for_other_user(not_author_client,
                                                      comment):
    """Авторизованный пользователь не может
    редактировать/удалять чужие комментарии.
    """
    edit_url = reverse('news:edit', args=(comment.pk,))
    delete_url = reverse('news:delete', args=(comment.pk,))

    response_edit = not_author_client.get(edit_url)
    response_delete = not_author_client.get(delete_url)

    assert response_edit.status_code == HTTPStatus.NOT_FOUND
    assert response_delete.status_code == HTTPStatus.NOT_FOUND


@pytest.mark.parametrize(
    'name',
    ('users:login', 'users:signup')
)
def test_auth_pages_available_for_anonymous_user(client, name):
    """Страницы регистрации, входа и выхода
    доступны анонимным пользователям.
    """
    url = reverse(name)
    response = client.get(url)
    assert response.status_code == HTTPStatus.OK
