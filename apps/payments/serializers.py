from rest_framework import serializers
from .models import Transaction

class TransactionSerializer(serializers.ModelSerializer):
    patient_name = serializers.SerializerMethodField()
    class Meta:
        model = Transaction
        fields = ["id","patient","patient_name","consultation","accountant","operation_type",
                  "method","fee","transaction_amount","initial_amount","final_amount",
                  "reason","status","date_time"]
        read_only_fields = ["id","date_time"]
    def get_patient_name(self, obj):
        if obj.patient: return str(obj.patient.user)
        return None