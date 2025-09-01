from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('book/', views.book_rooms, name='book_rooms'),
    path('randomize/', views.randomize, name='randomize'),
    path('reset/', views.reset_all, name='reset_all'),
]
