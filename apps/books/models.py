

from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.branches.models import Branch


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Author(models.Model):
    name = models.CharField(max_length=200, unique=True)
    biography = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Book(models.Model):
    isbn = models.CharField(
        max_length=20,
        unique=True,
        null=True,
        blank=True
    )

    title = models.CharField(max_length=255)

    author_ref = models.ForeignKey(
        Author,
        on_delete=models.PROTECT,
        related_name="books",
        null=True,
        blank=True,
    )

    publisher = models.CharField(max_length=200, blank=True)

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="books"
    )

    publication_year = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[
            MinValueValidator(1000),
            MaxValueValidator(9999)
        ]
    )

    edition = models.CharField(max_length=50, blank=True)
    language = models.CharField(max_length=50, default="English")
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["title"]

    def __str__(self):
        return f"{self.title} - {self.author_ref or 'Unknown Author'}"

    @property
    def total_copies(self):
        return self.copies.count()

    @property
    def available_copies(self):
        return self.copies.filter(
            status=BookCopy.Status.AVAILABLE
        ).count()


class BookCopy(models.Model):

    class Status(models.TextChoices):
        AVAILABLE = "AVAILABLE", "Available"
        ISSUED = "ISSUED", "Issued"
        RESERVED = "RESERVED", "Reserved"
        LOST = "LOST", "Lost"
        DAMAGED = "DAMAGED", "Damaged"

    book = models.ForeignKey(
        Book,
        on_delete=models.PROTECT,
        related_name="copies"
    )

    branch = models.ForeignKey(
        Branch,
        on_delete=models.PROTECT,
        related_name="book_copies"
    )

    accession_number = models.CharField(max_length=50, unique=True)
    barcode = models.CharField(max_length=100, unique=True)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.AVAILABLE
    )

    shelf_location = models.CharField(max_length=100, blank=True)
    acquired_at = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["branch", "accession_number"]
        indexes = [
            models.Index(fields=["book", "status"]),
            models.Index(fields=["branch", "status"]),
        ]

    def __str__(self):
        return (
            f"{self.accession_number} - "
            f"{self.book.title} ({self.branch.name})"
        )
