"""Тесты бизнес-логики приложения news."""
import pytest
from django.urls import reverse
from pytest_django.asserts import assertRedirects
from http import HTTPStatus

from news.models import Comment
from news.forms import WARNING


@pytest.mark.django_db
def test_anonymous_user_cannot_comment(client, news, form_data):
    """Анонимный пользователь не может отправить комментарий."""
    url = reverse('news:detail', args=(news.pk,))
    response = client.post(url, data=form_data)
    login_url = reverse('users:login')
    expected_url = f'{login_url}?next={url}'
    assertRedirects(response, expected_url)
    assert Comment.objects.count() == 0


@pytest.mark.django_db
def test_authenticated_user_can_comment(author_client,
                                        author, news, form_data):
    """Авторизованный пользователь может отправить комментарий."""
    url = reverse('news:detail', args=(news.pk,))
    response = author_client.post(url, data=form_data)
    expected_url = reverse('news:detail', args=(news.pk,)) + '#comments'
    assertRedirects(response, expected_url)
    assert Comment.objects.count() == 1
    comment = Comment.objects.get()
    assert comment.text == form_data['text']
    assert comment.news == news
    assert comment.author == author


@pytest.mark.django_db
def test_comment_with_bad_word_not_published(author_client,
                                             news, form_data_with_bad_word):
    """Комментарий с запрещённым словом не публикуется и возвращает ошибку."""
    url = reverse('news:detail', args=(news.pk,))
    response = author_client.post(url, data=form_data_with_bad_word)
    assert Comment.objects.count() == 0
    assert 'form' in response.context
    assert response.context['form'].errors
    assert WARNING in str(response.context['form'].errors)


@pytest.mark.django_db
def test_user_can_edit_own_comment(author_client, author, news, comment):
    """Авторизованный пользователь может редактировать свой комментарий."""
    url = reverse('news:edit', args=(comment.pk,))
    new_text = 'Отредактированный комментарий'
    response = author_client.post(url, data={'text': new_text})
    expected_url = reverse('news:detail', args=(news.pk,)) + '#comments'
    assertRedirects(response, expected_url)
    comment.refresh_from_db()
    assert comment.text == new_text


@pytest.mark.django_db
def test_user_can_delete_own_comment(author_client, comment):
    """Авторизованный пользователь может удалять свой комментарий."""
    comment_id = comment.pk
    news_id = comment.news.pk
    url = reverse('news:delete', args=(comment_id,))
    response = author_client.post(url)
    expected_url = reverse('news:detail', args=(news_id,)) + '#comments'
    assertRedirects(response, expected_url)
    assert Comment.objects.filter(pk=comment_id).count() == 0


@pytest.mark.django_db
def test_user_cannot_edit_other_comment(not_author_client, comment):
    """Авторизованный пользователь не может редактировать чужой комментарий."""
    url = reverse('news:edit', args=(comment.pk,))
    response = not_author_client.get(url)
    assert response.status_code == HTTPStatus.NOT_FOUND


@pytest.mark.django_db
def test_user_cannot_delete_other_comment(not_author_client, comment):
    """Авторизованный пользователь не может удалять чужой комментарий."""
    url = reverse('news:delete', args=(comment.pk,))
    response = not_author_client.get(url)
    assert response.status_code == HTTPStatus.NOT_FOUND
    assert Comment.objects.filter(pk=comment.pk).count() == 1
