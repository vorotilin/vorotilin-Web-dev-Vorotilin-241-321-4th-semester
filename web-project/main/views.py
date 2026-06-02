from django.shortcuts import get_object_or_404, render, redirect
from django.http import Http404
from django.utils import timezone
from datetime import timedelta
from django.db.models import Count, Sum, Avg, F, Q
from django.core.cache import cache
from django.views.decorators.cache import cache_page

from .models import Categories, Dishes, Orders, Ingredients, Roles, Tags, Promotions
from .forms import TagForm, DishUploadForm, DishForm


def index(request):
    now = timezone.now()
    hits = Dishes.available.filter(feature='hit').order_by('-created_at')[:5]
    active_promos = Promotions.objects.filter(
        started_at__lte=now
    ).filter(
        Q(finished_at__isnull=True) | Q(finished_at__gte=now)
    ).order_by('-started_at')[:4]
    categories_stats = Categories.objects.annotate(
        total_dishes=Count('dishes'),
        avg_price=Avg('dishes__price')
    ).order_by('name')
    context = {
        'hits': hits,
        'active_promos': active_promos,
        'categories_stats': categories_stats,
    }
    return render(request, 'main/index.html', context)


def category_detail(request, slug):
    category = get_object_or_404(Categories, slug=slug)
    dishes = Dishes.available.select_related('category', 'promotion').filter(category=category).order_by('name')
    context = {'category': category, 'dishes': dishes}
    return render(request, 'main/category_detail.html', context)


def dish_detail(request, pk):
    dish = get_object_or_404(
        Dishes.objects.prefetch_related('tags', 'dish_ingredients__ingredient'),
        pk=pk
    )
    context = {'dish': dish}
    return render(request, 'main/dish_detail.html', context)


def hits(request):
    dishes = Dishes.available.filter(feature='hit').order_by('-created_at')
    context = {'dishes': dishes}
    return render(request, 'main/hits.html', context)


def new_dishes(request):
    thirty_days_ago = timezone.now() - timedelta(days=30)
    dishes = Dishes.available.filter(created_at__gte=thirty_days_ago).order_by('-created_at')
    context = {'dishes': dishes}
    return render(request, 'main/new_dishes.html', context)


def active_promotions(request):
    now = timezone.now()
    dishes = Dishes.available.filter(
        promotion__started_at__lte=now,
        promotion__finished_at__gte=now
    ).order_by('promotion', 'name')
    context = {'dishes': dishes}
    return render(request, 'main/promotions.html', context)


def order_detail(request, pk):
    order = get_object_or_404(Orders.objects.select_related('user').prefetch_related('items'), pk=pk)
    context = {'order': order}
    return render(request, 'main/order_detail.html', context)


def orders_in_progress(request):
    orders = Orders.objects.filter(
        status__in=['new', 'preparing', 'delivering']
    ).order_by('created_at')
    context = {'orders': orders}
    return render(request, 'main/orders_in_progress.html', context)


def completed_orders(request):
    orders = Orders.objects.filter(
        status='completed',
        is_paid=True
    ).order_by('-created_at')
    context = {'orders': orders}
    return render(request, 'main/completed_orders.html', context)


def expired_ingredients(request):
    today = timezone.now().date()
    ingredients = Ingredients.objects.filter(
        expiration_date__lt=today
    ).order_by('expiration_date')
    context = {'ingredients': ingredients}
    return render(request, 'main/expired_ingredients.html', context)


def available_dishes(request):
    dishes = Dishes.available.exclude(feature='').order_by('category__name', 'name')
    context = {'dishes': dishes}
    return render(request, 'main/available_dishes.html', context)


def dishes_without_promotions(request):
    dishes = Dishes.available.exclude(promotion__isnull=False).order_by('name')
    context = {'dishes': dishes}
    return render(request, 'main/dishes_without_promotions.html', context)


def role_users(request, pk):
    role = get_object_or_404(Roles, pk=pk)
    users = role.users.order_by('last_name', 'first_name')
    context = {'role': role, 'users': users}
    return render(request, 'main/role_users.html', context)


def tag_list(request):
    tags = Tags.objects.order_by('name')
    context = {'tags': tags}
    return render(request, 'main/tag_list.html', context)


def tag_create(request):
    form = TagForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('main:tag-list')
    context = {'form': form}
    return render(request, 'main/tag_form.html', context)


def tag_update(request, pk):
    tag = get_object_or_404(Tags, pk=pk)
    form = TagForm(request.POST or None, instance=tag)
    if form.is_valid():
        form.save()
        return redirect('main:tag-list')
    context = {'form': form}
    return render(request, 'main/tag_form.html', context)


def tag_delete(request, pk):
    tag = get_object_or_404(Tags, pk=pk)
    if request.method == 'POST':
        tag.delete()
        return redirect('main:tag-list')
    context = {'tag': tag}
    return render(request, 'main/tag_confirm_delete.html', context)


def statistics(request):
    categories = Categories.objects.annotate(
        total_dishes=Count('dishes')
    ).order_by('-total_dishes')

    orders = Orders.objects.filter(
        status='completed'
    ).annotate(
        items_count=Count('items')
    ).order_by('-created_at')

    category_revenue = Categories.objects.annotate(
        avg_price=Avg('dishes__price'),
        total_dishes=Count('dishes')
    ).order_by('-avg_price')

    total_revenue = Orders.objects.filter(
        status='completed',
        is_paid=True
    ).aggregate(
        revenue=Sum('total_price'),
        orders_count=Count('id'),
        average_check=Avg('total_price')
    )

    context = {
        'categories': categories,
        'orders': orders,
        'category_revenue': category_revenue,
        'total_revenue': total_revenue,
    }
    return render(request, 'main/statistics.html', context)


def dish_upload(request, pk):
    try:
        dish = Dishes.objects.get(pk=pk)
    except Dishes.DoesNotExist:
        raise Http404('Блюдо не найдено')
    if request.method == 'POST':
        form = DishUploadForm(request.POST, request.FILES, instance=dish)
        if form.is_valid():
            form.save()
            return redirect('main:dish-detail', pk=dish.pk)
    else:
        form = DishUploadForm(instance=dish)
    return render(request, 'main/dish_upload.html', {'form': form, 'dish': dish})


@cache_page(60 * 15)
def promotions_list(request):
    promotions = Promotions.objects.all()
    return render(request, 'main/promotions_list.html', {'promotions': promotions})


def dish_search(request):
    query = request.GET.get('q', '')
    dishes = Dishes.objects.none()
    if query:
        dishes = Dishes.available.filter(name__icontains=query)
    names = Dishes.available.values('name', 'price').order_by('name')
    name_list = Dishes.available.values_list('name', flat=True)
    total = Dishes.available.count()
    has_hits = Dishes.available.filter(feature='hit').exists()
    context = {
        'query': query,
        'dishes': dishes,
        'names': names,
        'name_list': name_list,
        'total': total,
        'has_hits': has_hits,
    }
    return render(request, 'main/dish_search.html', context)


def cancel_old_orders(request):
    updated = Orders.objects.filter(status='new').update(status='cancelled')
    context = {'updated': updated}
    return render(request, 'main/cancel_result.html', context)


def delete_unavailable_dishes(request):
    if request.method == 'POST':
        deleted_count, _ = Dishes.objects.filter(is_available=False).delete()
        return render(request, 'main/delete_result.html', {'deleted': deleted_count})
    count = Dishes.objects.filter(is_available=False).count()
    return render(request, 'main/delete_confirm.html', {'count': count})


def apply_discount(request):
    Dishes.objects.filter(feature='promo').update(price=F('price') * 9 / 10)
    dishes = Dishes.objects.filter(feature='promo').values('name', 'price')
    context = {'dishes': dishes}
    return render(request, 'main/discount_result.html', context)


def dish_list(request):
    dishes = Dishes.objects.select_related('category').order_by('category__name', 'name')
    context = {'dishes': dishes}
    return render(request, 'main/dish_list.html', context)


def dish_create(request):
    form = DishForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('main:dish-list')
    return render(request, 'main/dish_form.html', {'form': form, 'action': 'Добавить блюдо'})


def dish_edit(request, pk):
    dish = get_object_or_404(Dishes, pk=pk)
    form = DishForm(request.POST or None, instance=dish)
    if form.is_valid():
        form.save()
        return redirect('main:dish-detail', pk=dish.pk)
    return render(request, 'main/dish_form.html', {'form': form, 'action': 'Редактировать блюдо', 'dish': dish})


def dish_delete_view(request, pk):
    dish = get_object_or_404(Dishes, pk=pk)
    if request.method == 'POST':
        dish.delete()
        return redirect('main:dish-list')
    return render(request, 'main/dish_delete.html', {'dish': dish})


def category_stats(request):
    stats = cache.get('category_stats')
    if stats is None:
        stats = list(Categories.objects.annotate(
            total=Count('dishes')
        ).values('name', 'total'))
        cache.set('category_stats', stats, 60 * 10)
    return render(request, 'main/category_stats.html', {'stats': stats})
