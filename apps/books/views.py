
from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import render, redirect, get_object_or_404

from apps.books.models import Book, Category, BookCopy
from apps.books.forms import BookForm, BookCopyForm
from apps.books.services.book_service import BookService


def book_list(request):

    search_query = request.GET.get("q", "").strip()
    category_id = request.GET.get("category", "")
    status = request.GET.get("status", "")

    books = BookService.get_books(
        search_query=search_query,
        category_id=category_id or None,
        status=status,
    )

    paginator = Paginator(books, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    context = {
        "page_obj": page_obj,
        "categories": Category.objects.all(),
        "statistics": BookService.get_book_statistics(),
        "search_query": search_query,
        "selected_category": category_id,
        "selected_status": status,
    }

    return render(
        request,
        "books/book_list.html",
        context,
    )


def book_detail(request, pk):

    book = get_object_or_404(
        Book.objects.select_related("category").prefetch_related(
            "copies__branch"
        ),
        pk=pk,
    )

    return render(
        request,
        "books/book_detail.html",
        {"book": book},
    )


def book_create(request):

    if request.method == "POST":
        form = BookForm(request.POST)

        if form.is_valid():
            book = form.save()

            messages.success(
                request,
                f'Book "{book.title}" created successfully.',
            )

            return redirect(
                "books:book_detail",
                pk=book.pk,
            )

    else:
        form = BookForm()

    return render(
        request,
        "books/book_form.html",
        {
            "form": form,
            "page_title": "Add New Book",
        },
    )


def book_update(request, pk):

    book = get_object_or_404(Book, pk=pk)

    if request.method == "POST":
        form = BookForm(request.POST, instance=book)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Book updated successfully.",
            )

            return redirect(
                "books:book_detail",
                pk=book.pk,
            )

    else:
        form = BookForm(instance=book)

    return render(
        request,
        "books/book_form.html",
        {
            "form": form,
            "page_title": "Edit Book",
        },
    )


def book_copy_create(request, book_id):

    book = get_object_or_404(Book, pk=book_id)

    if request.method == "POST":
        form = BookCopyForm(request.POST)

        if form.is_valid():
            copy = form.save(commit=False)
            copy.book = book
            copy.save()

            messages.success(
                request,
                "Book copy added successfully.",
            )

            return redirect(
                "books:book_detail",
                pk=book.pk,
            )

    else:
        form = BookCopyForm()

    return render(
        request,
        "books/book_copy_form.html",
        {
            "form": form,
            "book": book,
        },
    )
