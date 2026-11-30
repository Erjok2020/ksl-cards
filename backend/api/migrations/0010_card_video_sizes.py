"""Record the exact size of each card's sign video.

original_size_bytes is the file the teacher uploaded and size_bytes is the
stored (compressed) file. Existing cards get size_bytes from their stored
video. Their original size was never recorded, so it stays 0.
"""

from pathlib import Path

from django.conf import settings
from django.db import migrations, models


def stored_video_size(card):
    name = card.video.name or ""
    if not name or name.startswith(("http://", "https://")):
        return 0
    try:
        return card.video.size
    except Exception:
        # Sample clips ship with the code when uploads live on a volume.
        bundled = Path(settings.BASE_DIR) / "media" / name
        return bundled.stat().st_size if bundled.is_file() else 0


def fill_size_bytes(apps, schema_editor):
    KSLCard = apps.get_model("api", "KSLCard")
    for card in KSLCard.objects.exclude(video="").iterator():
        size = stored_video_size(card)
        if size:
            KSLCard.objects.filter(pk=card.pk).update(size_bytes=size)


class Migration(migrations.Migration):
    dependencies = [
        ("api", "0009_widen_poster_column"),
    ]

    operations = [
        migrations.AddField(
            model_name="kslcard",
            name="original_size_bytes",
            field=models.PositiveIntegerField(
                default=0,
                help_text="Size of the uploaded video before compression. 0 if it was not uploaded through the app.",
            ),
        ),
        migrations.AddField(
            model_name="kslcard",
            name="size_bytes",
            field=models.PositiveIntegerField(default=0, help_text="Size of the stored sign video."),
        ),
        migrations.RunPython(fill_size_bytes, migrations.RunPython.noop),
    ]
