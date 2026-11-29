"""Komponen API yang dipakai bersama semua modul: pagination, penanganan error, dan throttle."""
import logging

from rest_framework.exceptions import ValidationError
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle
from rest_framework.views import exception_handler

logger = logging.getLogger("api")


class StandardPagination(PageNumberPagination):
    """?page=<n>&page_size=<n>. Urutan queryset harus deterministik supaya halaman tidak tumpang tindih."""

    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 100
    invalid_page_message = "Halaman tidak ditemukan."

    def get_paginated_response(self, data):
        return Response({
            "count": self.page.paginator.count,
            "page": self.page.number,
            "page_size": self.get_page_size(self.request),
            "total_pages": self.page.paginator.num_pages,
            "next": self.get_next_link(),
            "previous": self.get_previous_link(),
            "results": data,
        })

    def get_paginated_response_schema(self, schema):
        return {
            "type": "object",
            "required": ["count", "page", "page_size", "total_pages", "next", "previous", "results"],
            "properties": {
                "count": {"type": "integer", "example": 42},
                "page": {"type": "integer", "example": 1},
                "page_size": {"type": "integer", "example": 10},
                "total_pages": {"type": "integer", "example": 5},
                "next": {"type": "string", "format": "uri", "nullable": True},
                "previous": {"type": "string", "format": "uri", "nullable": True},
                "results": schema,
            },
        }


class AuthRateThrottle(AnonRateThrottle):
    """Batas ketat untuk login dan register (scope 'auth') supaya password tidak bisa ditebak massal."""

    scope = "auth"


ERROR_CODES = {
    400: "bad_request",
    401: "not_authenticated",
    403: "permission_denied",
    404: "not_found",
    405: "method_not_allowed",
    415: "unsupported_media_type",
    429: "throttled",
}


def api_exception_handler(exc, context):
    """Semua error API memakai satu bentuk: {success, code, message, errors}."""
    response = exception_handler(exc, context)

    if response is None:  # error tak terduga: catat lengkap, kirim pesan umum ke klien
        logger.error("Unhandled error in %s", type(context["view"]).__name__, exc_info=exc)
        return Response(
            {"success": False, "code": "server_error", "message": "Terjadi kesalahan pada server.", "errors": None},
            status=500,
        )

    if isinstance(exc, ValidationError):
        code, message = "validation_error", "Data yang dikirim tidak valid."
        errors = response.data if isinstance(response.data, dict) else {"non_field_errors": response.data}
    else:
        code = ERROR_CODES.get(response.status_code, "error")
        detail = response.data.get("detail") if isinstance(response.data, dict) else None
        message = str(detail) if detail else "Permintaan tidak dapat diproses."
        errors = None

    response.data = {"success": False, "code": code, "message": message, "errors": errors}
    return response