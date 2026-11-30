"""Label seed content as provisional.

seed_lessons only ever uses videos under samples/ (the placeholder clips and
the recordings in samples/recordings/). Teacher uploads are stored under
signs/, so marking cards whose video is under samples/ marks exactly the seed
content already in the database.
"""

from django.db import migrations, models


def mark_seed_content(apps, schema_editor):
    KSLCard = apps.get_model("api", "KSLCard")
    KSLCard.objects.filter(video__startswith="samples/").update(provisional=True)


class Migration(migrations.Migration):
    dependencies = [
        ("api", "0010_card_video_sizes"),
    ]

    operations = [
        migrations.AddField(
            model_name="kslcard",
            name="provisional",
            field=models.BooleanField(
                default=False,
                help_text="Seed content: labelled provisional until a Deaf KSL reviewer has reviewed it.",
            ),
        ),
        migrations.RunPython(mark_seed_content, migrations.RunPython.noop),
    ]
