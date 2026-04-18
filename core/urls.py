from django.contrib import admin
from django.urls import path
from books import views

urlpatterns = [
    # Admin interface
    path('admin/', admin.site.urls),
    
    # Web Frontend
    path('', views.book_search, name='search_home'),
    
    # API Endpoints
    path('api/books/', views.api_book_list, name='api_book_list'),
    path('api/query/', views.api_rag_query, name='api_rag_query'),
]