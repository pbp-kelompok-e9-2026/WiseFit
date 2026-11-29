"""Izin akses API. Aturannya sama dengan versi web (access.py), dalam bentuk permission class DRF.

- IsRegularUser: user biasa dan superuser. Akun Analyzer ditolak (403), seperti `user_pages_only`.
- IsAnalyzerOrSuperuser: akun di grup Analyzer atau superuser, seperti `analyzer_required`.
- Belum login mendapat 401 (bukan 403), karena TokenAuthentication menyediakan header WWW-Authenticate.
"""
from rest_framework.permissions import BasePermission

from .access import can_open_analyzer, is_analyzer


class IsRegularUser(BasePermission):
    message = "Akun Analyzer memakai ruang Analyzer, bukan halaman pribadi."

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and not is_analyzer(user))


class IsAnalyzerOrSuperuser(BasePermission):
    message = "Hanya akun Analyzer atau superuser yang boleh membuka ini."

    def has_permission(self, request, view):
        return can_open_analyzer(request.user)