from django.urls import path
from . import views

app_name = 'main'

urlpatterns = [
    path('', views.index, name='index'),
    path('category/<slug:slug>/', views.category_detail, name='category-detail'),
    path('dish/<int:pk>/', views.dish_detail, name='dish-detail'),
    path('hits/', views.hits, name='hits'),
    path('new/', views.new_dishes, name='new-dishes'),
    path('promotions/', views.active_promotions, name='active-promotions'),
    path('orders/<int:pk>/', views.order_detail, name='order-detail'),
    path('orders/in-progress/', views.orders_in_progress, name='orders-in-progress'),
    path('orders/completed/', views.completed_orders, name='completed-orders'),
    path('ingredients/expired/', views.expired_ingredients, name='expired-ingredients'),
    path('dishes/featured/', views.available_dishes, name='available-dishes'),
    path('dishes/no-promo/', views.dishes_without_promotions, name='dishes-without-promotions'),
    path('statistics/', views.statistics, name='statistics'),
    path('roles/<int:pk>/users/', views.role_users, name='role-users'),
    path('tags/', views.tag_list, name='tag-list'),
    path('tags/create/', views.tag_create, name='tag-create'),
    path('tags/<int:pk>/edit/', views.tag_update, name='tag-update'),
    path('tags/<int:pk>/delete/', views.tag_delete, name='tag-delete'),
]