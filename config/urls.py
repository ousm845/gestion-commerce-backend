from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('apps.users.urls')),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/zones/', include('apps.zones.urls')),
    path('api/stocks/', include('apps.stocks.urls')),
    path('api/products/', include('apps.products.urls')),
    path('api/supply/', include('apps.supply.urls')),
    path('api/transfers/', include('apps.transfers.urls')),
    path('api/sales/', include('apps.sales.urls')),
    path('api/finance/', include('apps.finance.urls')),
    path('api/logistics/', include('apps.logistics.urls')),
    path('api/personnel/', include('apps.personnel.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
