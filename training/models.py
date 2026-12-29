from django.db import models  # Django model fields


class TrainingVideo(models.Model):  # A training video students must watch
    title = models.CharField(max_length=150)  # Video title
    description = models.TextField(blank=True)  # Short description
    video_file = models.FileField(upload_to='videos/', blank=True)  # Uploaded video (used in Part 3)
    created_at = models.DateTimeField(auto_now_add=True)  # Created time

    def __str__(self):  # Text shown for this object
        return self.title  # Show the title
