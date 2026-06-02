from django.urls import path
from .views import (
    RegisterView, LoginAPIView, ProfileView,
    ChangePasswordView,UploadPhotoView, NotificationsView,
    BadgesView, UserListAPIView, RecentActivityView, FavoriteCategoriesView
)

urlpatterns = [
    path('', UserListAPIView.as_view(), name='user-list'),
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginAPIView.as_view(), name='login'),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('profile/password/', ChangePasswordView.as_view(), name='change-password'),
    path('profile/photo/', UploadPhotoView.as_view(), name='upload-photo'),
    path('notifications/', NotificationsView.as_view(), name='notifications'),
    path('badges/', BadgesView.as_view(), name='badges'),
    path('recent/', RecentActivityView.as_view(), name='recent'),
    path('categories/', FavoriteCategoriesView.as_view(), name='categories'),

]