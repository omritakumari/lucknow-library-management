
from django.test import TestCase
from django.urls import reverse

from apps.dashboard.services.dashboard_service import DashboardService
from apps.branches.models import Branch
from apps.books.models import Author, Book, BookCopy, Category


class DashboardViewTests(TestCase):

    def test_dashboard_home_returns_200(self):
        response = self.client.get(reverse("dashboard:home"))

        self.assertEqual(response.status_code, 200)

    def test_dashboard_uses_correct_template(self):
        response = self.client.get(reverse("dashboard:home"))

        self.assertTemplateUsed(
            response,
            "dashboard/dashboard.html"
        )

    def test_dashboard_contains_statistics(self):
        response = self.client.get(reverse("dashboard:home"))

        self.assertIn("statistics", response.context)
        self.assertEqual(
            response.context["statistics"]["total_branches"],
            0
        )

    def test_dashboard_contains_branch_data(self):
        response = self.client.get(reverse("dashboard:home"))

        self.assertIn("branches", response.context)
        self.assertEqual(response.context["branches"].count(), 0)


class DashboardServiceTests(TestCase):

    def setUp(self):
        self.branch = Branch.objects.create(
            branch_code="TEST-LKO",
            name="Test Library Branch"
        )

        self.category = Category.objects.create(
            name="Test Programming"
        )

        self.author = Author.objects.create(
            name="Test Author"
        )

        self.book = Book.objects.create(
            title="Python Testing",
            author_ref=self.author,
            category=self.category
        )

        self.copy = BookCopy.objects.create(
            book=self.book,
            branch=self.branch,
            accession_number="TEST-ACC-001",
            barcode="TEST-BAR-001"
        )

    def test_dashboard_statistics_count_books(self):
        statistics = DashboardService.get_dashboard_statistics()

        self.assertEqual(statistics["total_books"], 1)
        self.assertEqual(statistics["total_copies"], 1)
        self.assertEqual(statistics["available_copies"], 1)

    def test_branch_statistics_count_books_and_copies(self):
        branches = DashboardService.get_branch_statistics()

        self.assertEqual(branches.count(), 1)

        branch = branches.first()

        self.assertEqual(branch.total_books, 1)
        self.assertEqual(branch.total_copies, 1)
