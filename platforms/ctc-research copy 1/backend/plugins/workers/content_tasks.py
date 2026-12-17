"""Content processing background tasks for Operit Custom Platform Research.

Uses ``@task`` from ``django_fusion.tasks`` for broker-agnostic enqueue.
"""

from __future__ import annotations

import logging

from django_fusion.tasks import task

logger = logging.getLogger(__name__)


@task(queue="content", max_retries=3)
def process_uploaded_video(video_id: int):
    """Transcode and generate a thumbnail for a newly uploaded video.

    Requires ``ffmpeg`` to be available on the worker host.  If the video
    is already processed (has a thumbnail), this task is idempotent and
    returns early.
    """
    try:
        from apps.content.models import Video  # noqa: PLC0415
        video = Video.objects.filter(id=video_id).first()
    except ImportError:
        logger.warning("Video model not available — skipping.")
        return

    if video is None:
        logger.warning("Video %d not found.", video_id)
        return

    # Idempotency: skip if already processed
    if getattr(video, "thumbnail", None) or getattr(video, "transcoded", False):
        logger.info("Video %d already processed — skipping.", video_id)
        return

    import subprocess
    import tempfile
    from pathlib import Path

    source_path = Path(video.file.path) if hasattr(video, "file") and video.file else None
    if source_path is None or not source_path.exists():
        logger.warning("Video %d has no source file.", video_id)
        return

    # Generate thumbnail at 5 seconds
    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as thumb:
        thumb_path = Path(thumb.name)

    try:
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-i", str(source_path),
                "-ss", "00:00:05",
                "-vframes", "1",
                "-q:v", "2",
                str(thumb_path),
            ],
            capture_output=True,
            timeout=120,
            check=True,
        )

        # Attach thumbnail to the Video model
        from django.core.files import File
        with open(thumb_path, "rb") as f:
            video.thumbnail.save(
                f"thumb_{video_id}.jpg",
                File(f),
                save=True,
            )

        video.transcoded = True
        video.save(update_fields=["transcoded"])
        logger.info("Video %d processed successfully.", video_id)

    except subprocess.CalledProcessError as exc:
        logger.error("ffmpeg failed for video %d: %s", video_id, exc.stderr)
        raise
    finally:
        if thumb_path.exists():
            thumb_path.unlink()
