from django.urls import path
from . import api_views

app_name = 'dashboard_api'

urlpatterns = [
    path('profile/', api_views.profile_api_view, name='profile_api'),
    path('profile/edit/', api_views.edit_profile_api_view, name='edit_profile_api'),
    path('profile/delete/', api_views.delete_account_api_view, name='delete_account_api'),
    path('summary/', api_views.summary_api_view, name='summary_api'),
    path('profile/detail/', api_views.profile_detail_api_view, name='profile_detail_api'),
    path('challenges/', api_views.challenges_api_view, name='challenges_api'),
    path('challenges/<int:challenge_id>/join/', api_views.join_challenge_api_view, name='join_challenge_api'),
    path('challenges/<int:challenge_id>/progress/', api_views.update_progress_api_view, name='update_progress_api'),
    path('challenges/<int:challenge_id>/leave/', api_views.leave_challenge_api_view, name='leave_challenge_api'),
]