
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),

    path("books/", include("apps.books.urls")),
    path("members/", include("apps.members.urls")),
    path("reports/", include("apps.reports.urls")),

    path("", include("apps.dashboard.urls")),
]


