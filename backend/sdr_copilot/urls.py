from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import render
from django.http import HttpResponse

# Custom Error Views for 404 & 500
def custom_404_view(request, exception=None):
    return render(request, '404.html', status=404)

def custom_500_view(request):
    return render(request, '500.html', status=500)

def react_app_view(request, *args, **kwargs):
    """Serves the React Single Page Application (SPA)."""
    build_dir = getattr(settings, 'FRONTEND_BUILD_DIR', settings.BASE_DIR / 'frontend' / 'build')
    build_index = build_dir / 'index.html'
    if build_index.exists():
        with open(build_index, 'r', encoding='utf-8') as f:
            return HttpResponse(f.read(), content_type='text/html')
    return render(request, 'react_index.html')

handler404 = 'sdr_copilot.urls.custom_404_view'
handler500 = 'sdr_copilot.urls.custom_500_view'

urlpatterns = [
    path('admin/', admin.site.urls),

    # Enterprise REST API Endpoints
    path('api/', include('sdr_copilot.api_urls')),

    # React Enterprise Application SPA Routes
    path('app/', react_app_view, name='react_app'),
    re_path(r'^app/.*$', react_app_view, name='react_app_subroutes'),

    # Existing Modular Django Views (Preserving backward compatibility)
    path('', include('dashboard.urls')),
    path('accounts/', include('accounts.urls')),
    path('research/', include('research.urls')),
    path('outreach/', include('outreach.urls')),
    path('rag/', include('rag.urls')),
    path('chat/', include('chat.urls')),
    path('settings/', include('settings.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
