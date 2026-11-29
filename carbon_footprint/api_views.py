from decimal import Decimal

from django.conf import settings
from django.db.models import Max
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services
from .analysis import SOURCE_CHOICES, build_analysis, clean_filters
from .api_permissions import IsAnalyzerOrSuperuser, IsRegularUser
from .constants import CATEGORY_CHOICES, MATERIAL_CHOICES, PRICE_CURRENCY_LABEL
from .forms import reset_factors
from .models import CarbonEstimate
from .serializers import (
    CarbonEstimateSerializer,
    EstimateRowSerializer,
    FactorsInputSerializer,
    PreviewInputSerializer,
    build_factors_payload,
)
from .views import SORT_CHOICES, build_stats

CARBON = ["Carbon Footprint"]
ANALYZER = ["Carbon Footprint Analyzer"]

# Tiebreaker pk wajib: tanpa itu, baris dengan nilai sama bisa muncul dua kali atau hilang antar halaman.
API_SORTS = {
    "newest": ("-updated_at", "-pk"),
    "co2e_desc": ("-co2e_kg", "-pk"),
    "co2e_asc": ("co2e_kg", "pk"),
    "name": ("name", "pk"),
}


class UserApiMixin:
    """Halaman pribadi user: user biasa dan superuser. Akun Analyzer ditolak."""
    permission_classes = [IsRegularUser]


class AnalyzerApiMixin:
    """Ruang Analyzer: akun grup Analyzer atau superuser."""
    permission_classes = [IsAnalyzerOrSuperuser]


class UserEstimatesMixin(UserApiMixin):
    """Queryset selalu difilter per user, jadi data milik orang lain otomatis 404."""

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):  # dipanggil saat membuat dokumentasi
            return CarbonEstimate.objects.none()
        return CarbonEstimate.objects.filter(user=self.request.user)


class OptionsView(APIView):
    """Pilihan dropdown dan berat default per kategori, supaya Flutter tidak menyalin konstanta."""
    permission_classes = [IsAuthenticated]

    @extend_schema(tags=CARBON, summary="Pilihan dropdown dan berat default", responses=OpenApiTypes.OBJECT)
    def get(self, request):
        weights = services.current_category_weights()
        return Response({
            "materials": [{"value": v, "label": l} for v, l in MATERIAL_CHOICES],
            "categories": [{"value": v, "label": l, "default_weight_kg": weights.get(v)} for v, l in CATEGORY_CHOICES],
            "sorts": [{"value": v, "label": l} for v, l in SORT_CHOICES],
            "sources": [{"value": v, "label": l} for v, l in SOURCE_CHOICES],
            "currency": PRICE_CURRENCY_LABEL,
        })


# ---------- Halaman pribadi user ----------

class NumbersView(UserApiMixin, APIView):
    @extend_schema(
        tags=CARBON, summary="Angka satu item (halaman Numbers)",
        parameters=[OpenApiParameter("item", int, description="ID item. Kosong berarti item terbaru.")],
        responses=OpenApiTypes.OBJECT,
    )
    def get(self, request):
        estimates = CarbonEstimate.objects.filter(user=request.user)
        item_id = request.query_params.get("item", "")
        item = estimates.filter(pk=item_id).first() if item_id.isdigit() else None
        item = item or estimates.first()
        stats = None
        if item:
            stats = build_stats(
                wears=item.estimated_wears,
                cost_per_wear=item.cost_per_wear,
                carbon_kg=float(item.co2e_kg),
                score=item.score,
            )
        return Response({
            "item": CarbonEstimateSerializer(item).data if item else None,
            "stats": stats,
            "items": [{"id": e["pk"], "name": e["name"]} for e in estimates.values("pk", "name")],
            "currency": PRICE_CURRENCY_LABEL,
        })


@extend_schema_view(
    get=extend_schema(
        tags=CARBON, summary="Daftar estimasi (dipaginasi)",
        parameters=[
            OpenApiParameter("q", str, description="Cari berdasarkan nama item"),
            OpenApiParameter("material", str, enum=[v for v, _ in MATERIAL_CHOICES]),
            OpenApiParameter("sort", str, enum=list(API_SORTS), description="Default: newest"),
        ],
    ),
    post=extend_schema(
        tags=CARBON, summary="Tambah estimasi",
        request=CarbonEstimateSerializer, responses={201: CarbonEstimateSerializer},
    ),
)
class EstimateListCreateView(UserEstimatesMixin, generics.ListCreateAPIView):
    def get_serializer_class(self):
        return CarbonEstimateSerializer if self.request.method == "POST" else EstimateRowSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        params = self.request.query_params
        q = params.get("q", "").strip()
        if q:
            qs = qs.filter(name__icontains=q)
        material = params.get("material", "")
        if material in dict(MATERIAL_CHOICES):
            qs = qs.filter(material=material)
        return qs.order_by(*API_SORTS.get(params.get("sort"), API_SORTS["newest"]))

    def get_serializer_context(self):
        context = super().get_serializer_context()
        if self.request.method == "GET" and not getattr(self, "swagger_fake_view", False):
            # Satu query agregat di database, bukan memuat semua baris ke Python.
            peak = self.get_queryset().aggregate(peak=Max("co2e_kg"))["peak"]
            context["peak"] = float(peak) if peak else 0.0
        return context

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


@extend_schema(tags=CARBON)
class EstimateDetailView(UserEstimatesMixin, generics.RetrieveUpdateDestroyAPIView):
    serializer_class = CarbonEstimateSerializer


class EstimatePreviewView(UserApiMixin, APIView):
    """Pratinjau tanpa menyimpan dan tanpa memanggil Climatiq."""

    @extend_schema(tags=CARBON, summary="Pratinjau hasil (offline, tidak disimpan)",
                   request=PreviewInputSerializer, responses=OpenApiTypes.OBJECT)
    def post(self, request):
        serializer = PreviewInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        d = serializer.validated_data
        weight = d.get("weight_kg") or Decimal(str(services.category_weight(d["category"])))
        price = d.get("price")
        wears = d["estimated_wears"]
        co2e, _source = services.compute_co2e(d["material"], weight, None)
        return Response({
            "co2e": float(co2e),
            "weight": float(weight),
            "wears": wears,
            "cost_per_wear": float(price) / wears if price else None,
            "score": services.sustainability_score(co2e, wears),
            "will_use_climatiq": bool(price) and bool(getattr(settings, "CLIMATIQ_API_KEY", "")),
            "currency": PRICE_CURRENCY_LABEL,
        })


# ---------- Ruang Analyzer ----------

class AnalysisView(AnalyzerApiMixin, APIView):
    @extend_schema(
        tags=ANALYZER, summary="Analisis gabungan (anonim)",
        parameters=[
            OpenApiParameter("material", str, enum=[v for v, _ in MATERIAL_CHOICES]),
            OpenApiParameter("category", str, enum=[v for v, _ in CATEGORY_CHOICES]),
            OpenApiParameter("source", str, enum=[v for v, _ in SOURCE_CHOICES]),
        ],
        responses=OpenApiTypes.OBJECT,
    )
    def get(self, request):
        filters = clean_filters(request.query_params)
        return Response({
            "analysis": build_analysis(**filters),
            "filters": filters,
            "filtered": any(filters.values()),
        })


class FactorsView(AnalyzerApiMixin, APIView):
    @extend_schema(tags=ANALYZER, summary="Lihat faktor emisi dan berat kategori", responses=OpenApiTypes.OBJECT)
    def get(self, request):
        return Response(build_factors_payload())

    @extend_schema(tags=ANALYZER, summary="Ubah faktor (hanya key yang dikirim)",
                   request=FactorsInputSerializer, responses=OpenApiTypes.OBJECT)
    def put(self, request):
        serializer = FactorsInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        updated = serializer.save(request.user)
        message = "Faktor berhasil disimpan."
        if serializer.validated_data["recalculate"]:
            message += f" {updated} estimasi offline dihitung ulang."
        return Response({**build_factors_payload(), "recalculated": updated, "message": message})


class FactorsResetView(AnalyzerApiMixin, APIView):
    @extend_schema(tags=ANALYZER, summary="Kembalikan semua faktor ke bawaan",
                   request=None, responses=OpenApiTypes.OBJECT)
    def post(self, request):
        reset_factors()
        return Response({**build_factors_payload(), "message": "Faktor dikembalikan ke nilai bawaan."})