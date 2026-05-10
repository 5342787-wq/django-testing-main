from http import HTTPStatus

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from pytils.translit import slugify

from notes.models import Note

User = get_user_model()


class TestNotesLogic(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create_user(username='author',
                                              password='password')
        cls.other_user = User.objects.create_user(username='other',
                                                  password='password')
        cls.note = Note.objects.create(
            title='Авторская заметка',
            text='Исходный текст',
            slug='author-note',
            author=cls.author,
        )

    def test_auth_user_can_create_note(self):
        self.client.force_login(self.author)
        form_data = {
            'title': 'Новая заметка',
            'text': 'Текст новой заметки',
            'slug': 'new-note',
        }
        response = self.client.post(reverse('notes:add'), data=form_data)
        self.assertRedirects(response, reverse('notes:success'))
        self.assertEqual(Note.objects.filter(author=self.author,
                                             slug='new-note').count(), 1)

    def test_anonym_cannot_create_note(self):
        response = self.client.post(
            reverse('notes:add'),
            data={'title': 'Анонимная заметка',
                  'text': 'Текст', 'slug': 'anon-note'}
        )
        login_url = reverse('users:login')
        self.assertEqual(response.status_code, HTTPStatus.FOUND)
        self.assertEqual(response.url,
                         f'{login_url}?next={reverse("notes:add")}')
        self.assertFalse(Note.objects.filter(slug='anon-note').exists())

    def test_cannot_create_notes_with_equal_slug(self):
        self.client.force_login(self.author)
        response = self.client.post(
            reverse('notes:add'),
            data={'title': 'Повторный slug',
                  'text': 'Текст', 'slug': self.note.slug}
        )
        self.assertEqual(response.status_code, HTTPStatus.OK)
        form = response.context['form']
        self.assertIn('slug', form.errors)
        self.assertEqual(
            form.errors['slug'],
            [f'{self.note.slug} - такой slug уже существует,'
             f' придумайте уникальное значение!']
        )
        self.assertEqual(Note.objects.filter(slug=self.note.slug).count(), 1)

    def test_slug_is_generated_when_blank(self):
        self.client.force_login(self.author)
        title = 'Тестовая заметка'
        response = self.client.post(
            reverse('notes:add'),
            data={'title': title, 'text': 'Текст заметки', 'slug': ''}
        )
        self.assertRedirects(response, reverse('notes:success'))
        note = Note.objects.get(title=title)
        self.assertEqual(note.slug, slugify(title))

    def test_author_can_edit_own_note(self):
        self.client.force_login(self.author)
        url = reverse('notes:edit', args=(self.note.slug,))
        response = self.client.post(
            url,
            data={'title': 'Изменённая заметка',
                  'text': 'Обновлённый текст', 'slug': self.note.slug}
        )
        self.assertRedirects(response, reverse('notes:success'))
        self.note.refresh_from_db()
        self.assertEqual(self.note.title, 'Изменённая заметка')
        self.assertEqual(self.note.text, 'Обновлённый текст')

    def test_other_user_cannot_edit_note(self):
        self.client.force_login(self.other_user)
        url = reverse('notes:edit', args=(self.note.slug,))
        response = self.client.post(
            url,
            data={'title': 'Попытка редактирования',
                  'text': 'Текст', 'slug': self.note.slug}
        )
        self.assertEqual(response.status_code, HTTPStatus.NOT_FOUND)
        self.note.refresh_from_db()
        self.assertEqual(self.note.title, 'Авторская заметка')

    def test_author_can_delete_own_note(self):
        self.client.force_login(self.author)
        url = reverse('notes:delete', args=(self.note.slug,))
        response = self.client.post(url)
        self.assertRedirects(response, reverse('notes:success'))
        self.assertFalse(Note.objects.filter(pk=self.note.pk).exists())

    def test_other_user_cannot_delete_note(self):
        self.client.force_login(self.other_user)
        url = reverse('notes:delete', args=(self.note.slug,))
        response = self.client.post(url)
        self.assertEqual(response.status_code, HTTPStatus.NOT_FOUND)
        self.assertTrue(Note.objects.filter(pk=self.note.pk).exists())
