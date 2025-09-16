from rest_framework import serializers
from .models import Trip, LogEntry, Violation
import json

class TripSerializer(serializers.ModelSerializer):
    fuel_stops = serializers.SerializerMethodField()

    class Meta:
        model = Trip
        fields = "__all__"
        read_only_fields = ("driver",)

    def get_fuel_stops(self, obj):
        if obj.fuel_stops:
            if isinstance(obj.fuel_stops, str):
                try:
                    return json.loads(obj.fuel_stops)
                except json.JSONDecodeError:
                    return [obj.fuel_stops]
            elif isinstance(obj.fuel_stops, list):
                return obj.fuel_stops
        return []

class LogEntrySerializer(serializers.ModelSerializer):
    class Meta:
        model = LogEntry
        fields = "__all__"
        read_only_fields = ("driver",)

class ViolationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Violation
        fields = "__all__"
