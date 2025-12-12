from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('home.urls')),
    path('login/', include('login.urls')),
    path('home/', include('home.urls')),
    path('oauth/', include('social_django.urls', namespace='social')),
]
