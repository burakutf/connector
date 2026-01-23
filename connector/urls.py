"""
URL configuration for connector project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from apps.core.views import SchemaFieldsView, SyncCommitsView, PreviewCommitsView, SyncLogView, HomeView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', HomeView.as_view(), name='home'),
    path('api/schema/<str:provider>/fields/', SchemaFieldsView.as_view(), name='schema-fields'),
    path('api/sync/commits/', SyncCommitsView.as_view(), name='sync-commits'),
    path('api/preview/commits/', PreviewCommitsView.as_view(), name='preview-commits'),
    path('api/logs/', SyncLogView.as_view(), name='sync-logs'),
]
