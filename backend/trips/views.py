from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Trip, LogEntry, Violation
from .serializers import TripSerializer, LogEntrySerializer, ViolationSerializer
from .compliance import check_compliance

class TripViewSet(viewsets.ModelViewSet):
    serializer_class = TripSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        try:
            return Trip.objects.filter(driver=self.request.user)
        except Exception as e:
            print(f"Error fetching trips: {e}")
            return Trip.objects.none()

    def perform_create(self, serializer):
        try:
            serializer.save(driver=self.request.user)
        except Exception as e:
            print(f"Error creating trip: {e}")
            raise

class LogEntryViewSet(viewsets.ModelViewSet):
    serializer_class = LogEntrySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        try:
            return LogEntry.objects.filter(driver=self.request.user)
        except Exception as e:
            print(f"Error fetching log entries: {e}")
            return LogEntry.objects.none()

    def perform_create(self, serializer):
        try:
            log_entry = serializer.save(driver=self.request.user)
            try:
                check_compliance(log_entry)
            except Exception as e:
                print(f"Compliance check failed: {e}")
            return log_entry
        except Exception as e:
            print(f"Error creating log entry: {e}")
            raise

    @action(detail=True, methods=["get"])
    def violations(self, request, pk=None):
        try:
            log = self.get_object()
            violations = log.violations.all()
            return Response(ViolationSerializer(violations, many=True).data)
        except Exception as e:
            print(f"Error fetching violations: {e}")
            return Response({"error": "Could not fetch violations"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class ViolationViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ViolationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        try:
            return Violation.objects.filter(trip__driver=self.request.user)
        except Exception as e:
            print(f"Error fetching violations: {e}")
            return Violation.objects.none()
