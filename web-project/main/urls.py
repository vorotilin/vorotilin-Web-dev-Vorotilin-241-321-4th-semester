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
    path('dish/<int:pk>/upload/', views.dish_upload, name='dish-upload'),
    path('promotions-list/', views.promotions_list, name='promotions-list'),
    path('search/', views.dish_search, name='dish-search'),
    path('orders/cancel-old/', views.cancel_old_orders, name='cancel-old-orders'),
    path('dishes/delete-unavailable/', views.delete_unavailable_dishes, name='delete-unavailable'),
    path('dishes/apply-discount/', views.apply_discount, name='apply-discount'),
    path('category-stats/', views.category_stats, name='category-stats'),
    path('dishes/', views.dish_list, name='dish-list'),
    path('dishes/create/', views.dish_create, name='dish-create'),
    path('dishes/<int:pk>/edit/', views.dish_edit, name='dish-edit'),
    path('dishes/<int:pk>/delete/', views.dish_delete_view, name='dish-delete'),
]