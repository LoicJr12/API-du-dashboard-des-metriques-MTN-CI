from django.urls import path

from .views import RegisterAPIView, LoginAPIView, UserAPIView, RefreshAPIView, LogoutAPIView, VerifUserAPIView, \
    UserGroupAPIView, AppListAPIView, ServeurListAPIView, MetricsAppAPIView, MetricsServerAPIView, \
    RegisterMetricAPIView, UpdateUserAPIView

urlpatterns = [
    path('register', RegisterAPIView.as_view()),
    path('login', LoginAPIView.as_view()),
    path('user', UserAPIView.as_view()),
    path('group', UserGroupAPIView.as_view()),
    path('refresh', RefreshAPIView.as_view()),
    path('logout', LogoutAPIView.as_view()),
    path('verifuser', VerifUserAPIView.as_view()),
    path('listapp', AppListAPIView.as_view()),
    path('listserver', ServeurListAPIView.as_view()),
    path('register/metrics', RegisterMetricAPIView.as_view()),
    path('metricserver', MetricsServerAPIView.as_view()),
    path('metricsapp', MetricsAppAPIView.as_view()),
    path('updateuser', UpdateUserAPIView.as_view())
]