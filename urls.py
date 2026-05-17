from django.urls import path
from . import views

urlpatterns = [
    path('', views.landing, name='landing'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('change_language/', views.change_language, name='change_language'),
    path('weather/', views.weather_view, name='weather'),
    path('crop-recommend/', views.crop_recommend_view, name='crop_recommend'),
    path('fertilizer/', views.fertilizer_view, name='fertilizer'),
    path('disease/', views.disease_view, name='disease'),
    path('analyze/', views.analyze_leaf, name='analyze_leaf'),
]
