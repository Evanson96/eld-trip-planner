from django.db import models
from django.conf import settings
from django.utils import timezone


class Trip(models.Model):
    driver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="trips"
    )
    start_location = models.CharField(max_length=255)
    pickup_location = models.CharField(max_length=255)
    dropoff_location = models.CharField(max_length=255)
    distance_miles = models.FloatField()
    total_hours = models.FloatField()
    start_time = models.DateTimeField(default=timezone.now)  # ✅ explicit trip start
    created_at = models.DateTimeField(auto_now_add=True)
    fuel_stops = models.JSONField(default=list, blank=True)

    def save(self, *args, **kwargs):
        # Auto-generate fuel stops only if not already set
        if not self.fuel_stops and self.distance_miles > 0:
            stops = []
            miles = 1000
            while miles < self.distance_miles:
                stops.append(f"Mile {miles}")
                miles += 1000
            self.fuel_stops = stops
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Trip {self.id} - {self.driver.username}"


class LogEntry(models.Model):
    trip = models.ForeignKey(
        Trip,
        on_delete=models.CASCADE,
        related_name="logs"
    )
    driver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="logs"
    )
    status = models.CharField(
        max_length=20,
        choices=[
            ("off_duty", "Off Duty"),
            ("driving", "Driving"),
            ("on_duty", "On Duty"),
            ("sleeper", "Sleeper Berth"),
        ]
    )
    start_time = models.DateTimeField(default=timezone.now)  # ✅ precise log start
    end_time = models.DateTimeField(null=True, blank=True)   # ✅ block duration
    created_at = models.DateTimeField(auto_now_add=True)

    def duration_hours(self):
        if self.end_time:
            return round((self.end_time - self.start_time).total_seconds() / 3600, 2)
        return None

    def __str__(self):
        return f"{self.driver.username} - {self.status} ({self.start_time})"


class Violation(models.Model):
    trip = models.ForeignKey(
        Trip,
        on_delete=models.CASCADE,
        related_name="violations"
    )
    log_entry = models.ForeignKey(
        LogEntry,
        on_delete=models.CASCADE,
        related_name="violations"
    )
    rule = models.CharField(max_length=255)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Violation on Trip {self.trip.id}: {self.rule}"
