from django.db import migrations


def create_authors_from_existing_books(apps, schema_editor):
    Book = apps.get_model("books", "Book")
    Author = apps.get_model("books", "Author")

    database = schema_editor.connection.alias

    author_names = (
        Book.objects.using(database)
        .exclude(author__isnull=True)
        .exclude(author__exact="")
        .values_list("author", flat=True)
        .distinct()
    )

    for name in author_names:
        Author.objects.using(database).get_or_create(
            name=name.strip()
        )


class Migration(migrations.Migration):

    dependencies = [
        ("books", "0002_author"),
    ]

    operations = [
        migrations.RunPython(
            create_authors_from_existing_books,
            migrations.RunPython.noop,
        ),
    ]