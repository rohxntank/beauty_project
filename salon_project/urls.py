from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from salon import views as salon_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", salon_views.home, name="home"),
    path("accounts/", include("accounts.urls")),
    path("", include("salon.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
