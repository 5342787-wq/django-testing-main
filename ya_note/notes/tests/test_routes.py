from http import HTTPStatus

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from notes.models import Note

User = get_user_model()


class TestRoutes(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create_user(username='author',
                                              password='password')
        cls.reader = User.objects.create_user(username='reader',
                                              password='password')
        cls.note = Note.objects.create(
            title='Авторская заметка',
            text='Текст заметки',
            slug='author-note',
            author=cls.author,
        )

    def test_home_page__for_anonym(self):
        url = reverse('notes:home')
        response = self.client.get(url)
        self.assertEqual(response.status_code, HTTPStatus.OK)

    def test_authenticated_user_access_pages(self):
        self.client.force_login(self.author)
        for name in ('notes:list', 'notes:success', 'notes:add'):
            with self.subTest(name=name):
                url = reverse(name)
                response = self.client.get(url)
                self.assertEqual(response.status_code, HTTPStatus.OK)

    def test_note_detail_edit_delete_only_author(self):
        self.client.force_login(self.author)
        for name in ('notes:detail', 'notes:edit', 'notes:delete'):
            with self.subTest(name=name):
                url = reverse(name, args=(self.note.slug,))
                response = self.client.get(url)
                self.assertEqual(response.status_code, HTTPStatus.OK)

        self.client.force_login(self.reader)
        for name in ('notes:detail', 'notes:edit', 'notes:delete'):
            with self.subTest(name=name):
                url = reverse(name, args=(self.note.slug,))
                response = self.client.get(url)
                self.assertEqual(response.status_code, HTTPStatus.NOT_FOUND)

    def test_anonym_redirect_to_login(self):
        login_url = reverse('users:login')
        for name in ('notes:list', 'notes:success',
                     'notes:add', 'notes:detail',
                     'notes:edit', 'notes:delete'):
            with self.subTest(name=name):
                if name in ('notes:detail', 'notes:edit', 'notes:delete'):
                    url = reverse(name, args=(self.note.slug,))
                else:
                    url = reverse(name)
                response = self.client.get(url)
                self.assertEqual(response.status_code, HTTPStatus.FOUND)
                self.assertEqual(response.url, f'{login_url}?next={url}')

    def test_auth_pages_available_for_all(self):
        for name in ('users:login', 'users:signup'):
            with self.subTest(name=name):
                url = reverse(name)
                response = self.client.get(url)
                self.assertEqual(response.status_code, HTTPStatus.OK)

        logout_url = reverse('users:logout')
        response = self.client.post(logout_url)
        self.assertIn(response.status_code, (HTTPStatus.OK, HTTPStatus.FOUND))
