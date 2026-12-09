from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from .forms import ClothingReferenceForm, PurchaseAnalysisForm
from .models import ClothingReference, PurchaseAnalysis
from .services import analyze


class FormValidationMixin:
    form_class = None

    def validate(self, attrs):
        # Reuse the web form's cross-field rules, including material/weight and
        # PostgreSQL integer limits, without mutating the persisted instance.
        values = {
            name: getattr(self.instance, name)
            for name in self.form_class.Meta.fields
        } if self.instance else {}
        values.update(attrs)
        form = self.form_class(data=values)
        if not form.is_valid():
            raise serializers.ValidationError(form.errors)
        return attrs


class AnalysisResultSerializer(serializers.Serializer):
    cost_per_wear = serializers.DecimalField(max_digits=12, decimal_places=2)
    purchase_score = serializers.IntegerField(min_value=0, max_value=100)
    score_breakdown = serializers.DictField(child=serializers.DecimalField(max_digits=5, decimal_places=2))
    within_budget = serializers.BooleanField()
    meets_cpw_target = serializers.BooleanField()
    wears_to_target = serializers.IntegerField()
    months_to_target = serializers.IntegerField(allow_null=True)
    recommendation = serializers.ChoiceField(choices=PurchaseAnalysis.Decision.choices)
    recommendation_label = serializers.CharField()
    reason = serializers.CharField()
    rule_version = serializers.IntegerField()
    carbon_per_wear = serializers.DecimalField(max_digits=14, decimal_places=4, allow_null=True)


class ChoiceSerializer(serializers.Serializer):
    value = serializers.CharField()
    label = serializers.CharField()


class OptionsSerializer(serializers.Serializer):
    categories = ChoiceSerializer(many=True)
    existing_clothing = ChoiceSerializer(many=True)
    purposes = ChoiceSerializer(many=True)
    decisions = ChoiceSerializer(many=True)
    materials = ChoiceSerializer(many=True)


class PurchaseAnalysisSerializer(FormValidationMixin, serializers.ModelSerializer):
    form_class = PurchaseAnalysisForm
    result = serializers.SerializerMethodField()
    category_label = serializers.CharField(source="get_category_display", read_only=True)
    decision_label = serializers.CharField(source="get_decision_display", read_only=True)
    notice = serializers.CharField(read_only=True, default="")

    class Meta:
        model = PurchaseAnalysis
        fields = (
            "id", "clothing_name", "category", "category_label", "brand", "product_url",
            "material", "weight_kg", "existing_clothing", "purpose", "price", "budget",
            "expected_wears", "target_cpw", "wears_per_month", "decision", "decision_label",
            "decision_note", "decided_at", "carbon_kg_co2e", "carbon_reference",
            "carbon_source", "carbon_scope", "carbon_estimated_at", "rule_version",
            "created_at", "updated_at", "result", "notice",
        )
        read_only_fields = (
            "decision", "decision_note", "decided_at", "carbon_kg_co2e", "carbon_reference",
            "carbon_source", "carbon_scope", "carbon_estimated_at", "rule_version",
            "created_at", "updated_at",
        )

    @extend_schema_field(AnalysisResultSerializer)
    def get_result(self, obj):
        return AnalysisResultSerializer(analyze(obj)).data


class DecisionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PurchaseAnalysis
        fields = ("decision", "decision_note")
        extra_kwargs = {"decision": {"required": True}}


class ClothingReferenceSerializer(FormValidationMixin, serializers.ModelSerializer):
    form_class = ClothingReferenceForm
    category_label = serializers.CharField(source="get_category_display", read_only=True)

    class Meta:
        model = ClothingReference
        fields = (
            "id", "clothing_name", "category", "category_label", "brand", "product_url",
            "price", "material", "weight_kg", "source_name", "notes", "is_published",
            "created_by", "updated_by", "created_at", "updated_at",
        )
        read_only_fields = ("created_by", "updated_by", "created_at", "updated_at")


class PublicationSerializer(serializers.Serializer):
    is_published = serializers.BooleanField(required=True)
