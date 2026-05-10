from http import HTTPStatus
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from notes.forms import NoteForm
from notes.models import Note

User = get_user_model()


class TestNotesContent(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create_user(username='author',
                                              password='password')
        cls.other_user = User.objects.create_user(username='other',
                                                  password='password')

        cls.author_note = Note.objects.create(
            title='Авторская заметка',
            text='Текст автора',
            slug='author-note',
            author=cls.author,
        )
        cls.other_note = Note.objects.create(
            title='Чужая заметка',
            text='Текст чужого пользователя',
            slug='other-note',
            author=cls.other_user,
        )

    def test_notes_list_contains_object_list_context(self):
        self.client.force_login(self.author)
        response = self.client.get(reverse('notes:list'))
        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.assertIn('object_list', response.context)
        self.assertIn(self.author_note, response.context['object_list'])

    def test_notes_list_does_not_include_other_users_notes(self):
        self.client.force_login(self.author)
        response = self.client.get(reverse('notes:list'))
        self.assertNotIn(self.other_note, response.context['object_list'])

    def test_add_page_contains_form(self):
        self.client.force_login(self.author)
        response = self.client.get(reverse('notes:add'))
        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.assertIn('form', response.context)
        self.assertIsInstance(response.context['form'], NoteForm)

    def test_edit_page_contains_form(self):
        self.client.force_login(self.author)
        url = reverse('notes:edit', args=(self.author_note.slug,))
        response = self.client.get(url)
        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.assertIn('form', response.context)
        self.assertIsInstance(response.context['form'], NoteForm)
