from rest_framework import serializers
from .models import DiagnosisSuggestion, ImageAnalysis, ChronicAlert, TriageSession

class DiagnosisSerializer(serializers.ModelSerializer):
    class Meta:
        model = DiagnosisSuggestion
        fields = ["id","consultation","symptoms_input","differential_diagnosis","confidence","model_version","created_at"]
        read_only_fields = ["id","created_at"]

class ImageAnalysisSerializer(serializers.ModelSerializer):
    class Meta:
        model = ImageAnalysis
        fields = ["id","document","model_used","findings","confidence","analyzed_at","reviewed_by"]
        read_only_fields = ["id","analyzed_at"]

class ChronicAlertSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChronicAlert
        fields = ["id","patient","alert_type","risk_score","context_data","triggered_at",
                  "acknowledged","acknowledged_by","acknowledged_at"]
        read_only_fields = ["id","triggered_at","acknowledged_at"]

class TriageSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = TriageSession
        fields = ["id","patient","conversation","triage_outcome","summary",
                  "recommended_specialty","started_at","ended_at"]
        read_only_fields = ["id","started_at"]