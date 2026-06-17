from django.db import models


class Task(models.Model):
    title = models.CharField(max_length=255)
    priority = models.CharField(max_length=50, default="średni")
    status = models.CharField(max_length=50, default="do zrobienia")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Reminder(models.Model):
    name = models.CharField(max_length=255)
    reminder_datetime = models.DateTimeField()
    is_triggered = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
