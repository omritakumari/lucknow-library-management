
from django.urls import path

from apps.reports import views


app_name = "reports"

urlpatterns = [
    path("", views.report_home, name="home"),

    path(
        "inventory/",
        views.inventory_report,
        name="inventory",
    ),

    path(
        "circulation/",
        views.circulation_report,
        name="circulation",
    ),

    path(
        "fines/",
        views.fine_report,
        name="fines",
    ),
]
