from rest_framework import serializers
from .models import SubscriptionPlan, PatientSubscription

class PlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = SubscriptionPlan
        fields = ["id","name","description","price_cfa","duration_days"]

class SubscriptionSerializer(serializers.ModelSerializer):
    plan_detail = PlanSerializer(source="plan", read_only=True)
    class Meta:
        model = PatientSubscription
        fields = ["id","patient","plan","plan_detail","start_date","end_date","status"]
        read_only_fields = ["id","start_date","end_date","status"]
        extra_kwargs = {
            "patient": {"required": False}
        }

    def create(self, validated_data):
        from datetime import date, timedelta
        plan = validated_data["plan"]
        end = date.today() + timedelta(days=plan.duration_days)
        return PatientSubscription.objects.create(end_date=end, **validated_data)