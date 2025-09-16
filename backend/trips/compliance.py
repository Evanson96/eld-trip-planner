from datetime import timedelta
from .models import Violation, LogEntry

def check_compliance(log_entry):
    """Check FMCSA rules when a log entry is created."""

    trip = log_entry.trip
    driver = log_entry.driver
    violations = []

    # Rule 1: Max 11 hours driving per day
    driving_hours_today = LogEntry.objects.filter(
        driver=driver,
        status="driving",
        created_at__date=log_entry.created_at.date()
    ).aggregate(total=models.Sum("hours"))["total"] or 0
    if driving_hours_today > 11:
        violations.append(("11-hour rule", f"Exceeded 11 hours driving on {log_entry.created_at.date()}"))

    # Rule 2: Max 14 hours total on duty per day
    onduty_hours_today = LogEntry.objects.filter(
        driver=driver,
        created_at__date=log_entry.created_at.date()
    ).aggregate(total=models.Sum("hours"))["total"] or 0
    if onduty_hours_today > 14:
        violations.append(("14-hour rule", f"Exceeded 14 hours on duty on {log_entry.created_at.date()}"))

    # Rule 3: 30-min break after 8 hours
    if driving_hours_today > 8:
        last_break = LogEntry.objects.filter(driver=driver, status="off_duty").order_by("-created_at").first()
        if not last_break or (log_entry.created_at - last_break.created_at) > timedelta(hours=8):
            violations.append(("30-minute break", "Driver did not take a 30-minute break after 8 hours"))

    # Rule 4: 70 hours / 8 days
    past_8_days = log_entry.created_at - timedelta(days=8)
    total_hours_8days = LogEntry.objects.filter(
        driver=driver,
        created_at__gte=past_8_days
    ).aggregate(total=models.Sum("hours"))["total"] or 0
    if total_hours_8days > 70:
        violations.append(("70-hour rule", f"Exceeded 70 hours in an 8-day period (total {total_hours_8days}h)"))

    # Save violations
    for rule, msg in violations:
        Violation.objects.create(
            trip=trip,
            log_entry=log_entry,
            rule=rule,
            message=msg
        )

    return violations
