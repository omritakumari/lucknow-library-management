
from django.test import TestCase
from django.urls import reverse

from apps.books.models import Author, Book, BookCopy, Category
from apps.branches.models import Branch


class BookPageTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.branch = Branch.objects.create(
            branch_code="TEST-LKO",
            name="Test Branch",
            city="Lucknow",
        )

        cls.category = Category.objects.create(
            name="Test Programming",
            description="Test category",
        )

        # Create author separately.
        cls.author = Author.objects.create(
            name="Test Author"
        )

        cls.book = Book.objects.create(
            title="Python Testing",
            author_ref=cls.author,
            category=cls.category,
            publication_year=2025,
        )

        cls.copy = BookCopy.objects.create(
            book=cls.book,
            branch=cls.branch,
            accession_number="TEST-ACC-001",
            barcode="TEST-BAR-001",
            shelf_location="A-01",
        )

    def test_book_list_page_returns_200(self):
        response = self.client.get(reverse("books:book_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Python Testing")

    def test_book_detail_page_returns_200(self):
        response = self.client.get(
            reverse("books:book_detail", kwargs={"pk": self.book.pk})
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Python Testing")

    def test_add_book_page_returns_200(self):
        response = self.client.get(reverse("books:book_create"))
        self.assertEqual(response.status_code, 200)

    def test_edit_book_page_returns_200(self):
        response = self.client.get(
            reverse("books:book_update", kwargs={"pk": self.book.pk})
        )
        self.assertEqual(response.status_code, 200)

    def test_add_book_copy_page_returns_200(self):
        response = self.client.get(
            reverse(
                "books:book_copy_create",
                kwargs={"book_id": self.book.pk},
            )
        )
        self.assertEqual(response.status_code, 200)

    def test_search_books(self):
        response = self.client.get(
            reverse("books:book_list"),
            {"q": "Python"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Python Testing")

    def test_book_detail_shows_copy(self):
        response = self.client.get(
            reverse("books:book_detail", kwargs={"pk": self.book.pk})
        )
        self.assertContains(response, "TEST-ACC-001")
