
from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("circulation", "0002_reservation"),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[],
            state_operations=[
                migrations.RemoveConstraint(
                    model_name="loan",
                    name="unique_active_loan_per_copy",
                ),
            ],
        ),
    ]
