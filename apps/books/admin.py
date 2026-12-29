
from django.contrib import admin
from .models import Author, Category, Book, BookCopy


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ("name", "created_at")
    search_fields = ("name",)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "created_at")
    search_fields = ("name",)


class BookCopyInline(admin.TabularInline):
    model = BookCopy
    extra = 1
    fields = (
        "branch",
        "accession_number",
        "barcode",
        "status",
        "shelf_location",
        "acquired_at",
    )


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "author_ref",
        "isbn",
        "category",
        "total_copies_display",
        "available_copies_display",
        "is_active",
    )

    list_filter = (
        "category",
        "language",
        "is_active",
    )

    search_fields = (
        "title",
        "author_ref__name",
        "isbn",
        "publisher",
    )

    list_editable = ("is_active",)
    inlines = [BookCopyInline]

    @admin.display(description="Total Copies")
    def total_copies_display(self, obj):
        return obj.total_copies

    @admin.display(description="Available Copies")
    def available_copies_display(self, obj):
        return obj.available_copies


@admin.register(BookCopy)
class BookCopyAdmin(admin.ModelAdmin):
    list_display = (
        "accession_number",
        "book",
        "branch",
        "barcode",
        "status",
        "shelf_location",
    )

    list_filter = ("status", "branch")

    search_fields = (
        "accession_number",
        "barcode",
        "book__title",
        "book__author_ref__name",
    )