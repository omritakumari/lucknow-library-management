from django.db.models import Count, Q

from apps.books.models import Book, BookCopy


class BookService:

    @staticmethod
    def get_books(search_query="", category_id=None, status=None):

        books = Book.objects.select_related(
            "category",
            "author_ref",
        ).annotate(
            total_copies_count=Count("copies", distinct=True),
            available_copies_count=Count(
                "copies",
                filter=Q(
                    copies__status=BookCopy.Status.AVAILABLE
                ),
                distinct=True,
            ),
        )

        if search_query:
            books = books.filter(
                Q(title__icontains=search_query)
                | Q(author_ref__name__icontains=search_query)
                | Q(isbn__icontains=search_query)
                | Q(publisher__icontains=search_query)
            )

        if category_id:
            books = books.filter(category_id=category_id)

        if status == "active":
            books = books.filter(is_active=True)

        elif status == "inactive":
            books = books.filter(is_active=False)

        return books.order_by("title")

    @staticmethod
    def get_book_by_id(book_id):
        return Book.objects.select_related(
            "category",
            "author_ref",
        ).prefetch_related(
            "copies__branch"
        ).filter(
            id=book_id
        ).first()

    @staticmethod
    def get_book_statistics():
        return {
            "total_books": Book.objects.count(),

            "active_books": Book.objects.filter(
                is_active=True
            ).count(),

            "inactive_books": Book.objects.filter(
                is_active=False
            ).count(),

            "total_copies": BookCopy.objects.count(),

            "available_copies": BookCopy.objects.filter(
                status=BookCopy.Status.AVAILABLE
            ).count(),

            "issued_copies": BookCopy.objects.filter(
                status=BookCopy.Status.ISSUED
            ).count(),
        }