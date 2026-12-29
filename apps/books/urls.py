
from django.urls import path

from apps.books import views

app_name = "books"

urlpatterns = [
    path("", views.book_list, name="book_list"),

    path("add/", views.book_create, name="book_create"),

    path("<int:pk>/", views.book_detail, name="book_detail"),

    path("<int:pk>/edit/", views.book_update, name="book_update"),

    path(
        "<int:book_id>/copies/add/",
        views.book_copy_create,
        name="book_copy_create",
    ),
]
