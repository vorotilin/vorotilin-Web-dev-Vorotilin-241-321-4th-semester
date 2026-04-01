from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from datetime import timedelta
from django.db.models import Count, Sum, Avg

from django.shortcuts import redirect
from .models import Categories, Dishes, Orders, Ingredients, Roles, Tags
from .forms import TagForm


def index(request):
    categories = Categories.objects.prefetch_related('dishes').order_by('name')
    context = {'categories': categories}
    return render(request, 'main/index.html', context)


def category_detail(request, slug):
    category = get_object_or_404(Categories, slug=slug)
    dishes = Dishes.available.select_related('category', 'promotion').filter(category=category).order_by('name')
    context = {'category': category, 'dishes': dishes}
    return render(request, 'main/category_detail.html', context)


def dish_detail(request, pk):
    dish = get_object_or_404(
        Dishes.objects.select_related('category', 'promotion').prefetch_related('tags', 'dish_ingredients__ingredient'),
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
