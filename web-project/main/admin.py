from django.contrib import admin
from django.http import HttpResponse
from django.utils import timezone
import io
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import cm
from .models import Roles, Users, Categories, Promotions, Tags, Dishes, Ingredients, DishIngredients, Orders, OrderItems


class UsersInline(admin.TabularInline):
    model = Users
    extra = 0
    fields = ('phone', 'first_name', 'last_name', 'email')
    readonly_fields = ('phone',)
    show_change_link = True


class DishIngredientsInline(admin.TabularInline):
    model = DishIngredients
    extra = 1
    raw_id_fields = ('ingredient',)


class OrderItemsInline(admin.TabularInline):
    model = OrderItems
    extra = 0
    readonly_fields = ('dish_name', 'dish_price', 'quantity', 'get_total_display')

    @admin.display(description='Сумма')
    def get_total_display(self, obj):
        return f'{obj.get_total()} ₽'


class DishesInline(admin.TabularInline):
    model = Dishes
    extra = 0
    fields = ('name', 'price', 'is_available', 'feature')
    show_change_link = True


@admin.register(Roles)
class RolesAdmin(admin.ModelAdmin):
    list_display = ('name', 'description', 'user_count')
    search_fields = ('name',)
    inlines = [UsersInline]

    @admin.display(description='Кол-во пользователей')
    
    def user_count(self, obj):
        return obj.users.count()


@admin.register(Users)
class UsersAdmin(admin.ModelAdmin):
    list_display = ('phone', 'first_name', 'last_name', 'email', 'role', 'created_at')
    list_display_links = ('phone', 'first_name')
    list_filter = ('role', 'created_at')
    search_fields = ('phone', 'first_name', 'last_name', 'email')
    raw_id_fields = ('role',)
    readonly_fields = ('created_at',)
    date_hierarchy = 'created_at'


@admin.register(Categories)
class CategoriesAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'dish_count')
    list_display_links = ('name',)
    search_fields = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    inlines = [DishesInline]

    @admin.display(description='Кол-во блюд')
    def dish_count(self, obj):
        return obj.dishes.count()


@admin.register(Promotions)
class PromotionsAdmin(admin.ModelAdmin):
    list_display = ('name', 'started_at', 'finished_at', 'active_status')
    list_display_links = ('name',)
    search_fields = ('name',)
    readonly_fields = ('started_at',)
    date_hierarchy = 'started_at'
    inlines = [DishesInline]

    @admin.display(description='Активна', boolean=True)
    def active_status(self, obj):
        return obj.is_active()


@admin.register(Tags)
class TagsAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


def export_dishes_pdf(modeladmin, request, queryset):
    pdfmetrics.registerFont(TTFont('Arial', 'C:/Windows/Fonts/arial.ttf'))
    pdfmetrics.registerFont(TTFont('Arial-Bold', 'C:/Windows/Fonts/arialbd.ttf'))

    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    _, height = A4

    p.setFont('Arial-Bold', 16)
    p.drawString(2 * cm, height - 2 * cm, f'Меню Пельмешки — {timezone.now().strftime("%d.%m.%Y")}')

    p.setFont('Arial', 12)
    y = height - 3.5 * cm
    for dish in queryset:
        line = f'{dish.name}  |  {dish.category}  |  {dish.price} руб.  |  {dish.weight} г'
        p.drawString(2 * cm, y, line)
        y -= 0.8 * cm
        if y < 2 * cm:
            p.showPage()
            p.setFont('Arial', 12)
            y = height - 2 * cm

    p.save()
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="men.pdf"'
    return response

export_dishes_pdf.short_description = 'Экспортировать меню (PDF)'


def mark_available(modeladmin, request, queryset):
    queryset.update(is_available=True)

mark_available.short_description = 'Отметить как доступные'


@admin.register(Dishes)
class DishesAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'weight', 'feature', 'is_available', 'created_at')
    list_display_links = ('name',)
    list_filter = ('category', 'feature', 'is_available', 'promotion')
    search_fields = ('name', 'description', 'category__name')
    raw_id_fields = ('promotion',)
    readonly_fields = ('created_at',)
    date_hierarchy = 'created_at'
    filter_horizontal = ('tags',)
    inlines = [DishIngredientsInline]
    actions = [export_dishes_pdf, mark_available]


@admin.register(Ingredients)
class IngredientsAdmin(admin.ModelAdmin):
    list_display = ('name', 'unit', 'stock_quantity', 'expiration_date', 'expired_status')
    list_display_links = ('name',)
    list_filter = ('unit',)
    search_fields = ('name',)
    date_hierarchy = 'expiration_date'

    @admin.display(description='Просрочен', boolean=True)
    def expired_status(self, obj):
        return obj.is_expired()


@admin.register(DishIngredients)
class DishIngredientsAdmin(admin.ModelAdmin):
    list_display = ('dish', 'ingredient', 'quantity_required')
    list_display_links = ('dish',)
    search_fields = ('dish__name', 'ingredient__name')
    raw_id_fields = ('dish', 'ingredient')


@admin.register(Orders)
class OrdersAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer_name', 'phone', 'status', 'is_paid', 'total_price', 'created_at')
    list_display_links = ('id', 'customer_name')
    list_filter = ('status', 'is_paid', 'created_at')
    search_fields = ('customer_name', 'phone', 'address', 'user__phone')
    raw_id_fields = ('user',)
    readonly_fields = ('created_at', 'total_price')
    date_hierarchy = 'created_at'
    inlines = [OrderItemsInline]


@admin.register(OrderItems)
class OrderItemsAdmin(admin.ModelAdmin):
    list_display = ('order', 'dish_name', 'dish_price', 'quantity', 'item_total')
    list_display_links = ('order', 'dish_name')
    search_fields = ('dish_name', 'order__customer_name')
    raw_id_fields = ('order',)
    readonly_fields = ('dish_name', 'dish_price')

    @admin.display(description='Сумма позиции')
    def item_total(self, obj):
        return f'{obj.get_total()} ₽'