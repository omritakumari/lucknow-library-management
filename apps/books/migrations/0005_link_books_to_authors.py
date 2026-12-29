

from django.db import migrations


def link_books_to_authors(apps, schema_editor):
    Book = apps.get_model("books", "Book")
    Author = apps.get_model("books", "Author")

    database = schema_editor.connection.alias

    books = Book.objects.using(database).all()

    for book in books:
        author_name = book.author.strip()

        author, created = Author.objects.using(database).get_or_create(
            name=author_name
        )

        Book.objects.using(database).filter(
            pk=book.pk
        ).update(author_ref_id=author.pk)


class Migration(migrations.Migration):

    dependencies = [
        ("books", "0004_book_author_ref"),
    ]

    operations = [
        migrations.RunPython(
            link_books_to_authors,
            migrations.RunPython.noop,
        ),
    ]
