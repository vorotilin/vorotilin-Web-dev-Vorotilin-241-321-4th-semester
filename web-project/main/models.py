from django.db import models
from django.utils import timezone
from django.urls import reverse


class AvailableDishesManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(is_available=True)


class Roles(models.Model):
    name = models.CharField(max_length=100, verbose_name='Название')
    description = models.TextField(blank=True, verbose_name='Описание')

    class Meta:
        verbose_name = 'Роль'
        verbose_name_plural = 'Роли'
        ordering = ['name']

    def __str__(self):
        return self.name


class Users(models.Model):
    phone = models.CharField(max_length=20, unique=True, verbose_name='Телефон')
    password = models.CharField(max_length=128, verbose_name='Пароль')
    email = models.EmailField(blank=True, null=True, verbose_name='Email')
    first_name = models.CharField(max_length=100, verbose_name='Имя')
    last_name = models.CharField(max_length=100, verbose_name='Фамилия')
    role = models.ForeignKey(
        Roles,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='users',
        verbose_name='Роль'
    )
    created_at = models.DateTimeField(default=timezone.now, verbose_name='Дата регистрации')

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.first_name} {self.last_name} ({self.phone})'


class Categories(models.Model):
    name = models.CharField(max_length=100, verbose_name='Название')
    slug = models.SlugField(max_length=100, unique=True, verbose_name='URL')
    description = models.TextField(blank=True, verbose_name='Описание')

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('main:category-detail', kwargs={'slug': self.slug})


class Promotions(models.Model):
    name = models.CharField(max_length=200, verbose_name='Название')
    description = models.TextField(blank=True, verbose_name='Описание')
    url = models.URLField(blank=True, verbose_name='Ссылка на акцию')
    discount_percent = models.PositiveSmallIntegerField(default=0, verbose_name='Скидка, %')
    started_at = models.DateTimeField(default=timezone.now, verbose_name='Дата начала')
    finished_at = models.DateTimeField(null=True, blank=True, verbose_name='Дата окончания')

    class Meta:
        verbose_name = 'Акция'
        verbose_name_plural = 'Акции'
        ordering = ['-started_at']

    def __str__(self):
        return self.name

    def is_active(self):
        now = timezone.now()
        if self.finished_at:
            return self.started_at <= now <= self.finished_at
        return self.started_at <= now


class Tags(models.Model):
    name = models.CharField(max_length=100, verbose_name='Название')

    class Meta:
        verbose_name = 'Тег'
        verbose_name_plural = 'Теги'
        ordering = ['name']

    def __str__(self):
        return self.name


class Dishes(models.Model):
    FEATURE_CHOICES = [
        ('', 'Нет'),
        ('new', 'Новинка'),
        ('hit', 'Хит продаж'),
        ('promo', 'Акция'),
    ]

    name = models.CharField(max_length=200, verbose_name='Название')
    description = models.TextField(verbose_name='Описание')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Цена')
    weight = models.IntegerField(verbose_name='Вес (г)')
    image = models.ImageField(upload_to='dishes/', blank=True, null=True, verbose_name='Фото')
    nutrition_file = models.FileField(upload_to='nutrition/', blank=True, null=True, verbose_name='Файл КБЖУ')
    is_available = models.BooleanField(default=True, verbose_name='В наличии')
    category = models.ForeignKey(
        Categories,
        on_delete=models.CASCADE,
        related_name='dishes',
        verbose_name='Категория'
    )
    feature = models.CharField(
        max_length=10,
        choices=FEATURE_CHOICES,
        blank=True,
        default='',
        verbose_name='Особенность'
    )
    promotion = models.ForeignKey(
        Promotions,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='dishes',
        verbose_name='Акция'
    )
    tags = models.ManyToManyField(
        'Tags',
        blank=True,
        verbose_name='Теги'
    )
    ingredients_list = models.ManyToManyField(
        'Ingredients',
        through='DishIngredients',
        through_fields=('dish', 'ingredient'),
        verbose_name='Список ингредиентов'
    )
    created_at = models.DateTimeField(default=timezone.now, verbose_name='Дата добавления')

    objects = models.Manager()
    available = AvailableDishesManager()

    class Meta:
        verbose_name = 'Блюдо'
        verbose_name_plural = 'Блюда'
        ordering = ['category', 'name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('main:dish-detail', kwargs={'pk': self.pk})

    def price_with_discount(self, percent):
        from decimal import Decimal
        return self.price * (1 - Decimal(percent) / 100)

    @property
    def final_price(self):
        if self.promotion and self.promotion.is_active() and self.promotion.discount_percent > 0:
            return self.price_with_discount(self.promotion.discount_percent)
        return self.price


class Ingredients(models.Model):
    UNIT_CHOICES = [
        ('kg', 'кг'),
        ('g', 'г'),
        ('l', 'л'),
        ('ml', 'мл'),
        ('pcs', 'шт'),
    ]

    name = models.CharField(max_length=200, verbose_name='Название')
    unit = models.CharField(max_length=10, choices=UNIT_CHOICES, verbose_name='Единица измерения')
    stock_quantity = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Остаток на складе')
    expiration_date = models.DateField(verbose_name='Срок годности')

    class Meta:
        verbose_name = 'Ингредиент'
        verbose_name_plural = 'Ингредиенты'
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.get_unit_display()})'

    def is_expired(self):
        return self.expiration_date < timezone.now().date()


class DishIngredients(models.Model):
    dish = models.ForeignKey(
        Dishes,
        on_delete=models.CASCADE,
        related_name='dish_ingredients',
        verbose_name='Блюдо'
    )
    ingredient = models.ForeignKey(
        Ingredients,
        on_delete=models.CASCADE,
        related_name='dish_ingredients',
        verbose_name='Ингредиент'
    )
    quantity_required = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Требуемое количество')

    class Meta:
        verbose_name = 'Состав блюда'
        verbose_name_plural = 'Состав блюд'
        unique_together = ('dish', 'ingredient')

    def __str__(self):
        return f'{self.dish} — {self.ingredient}'


class Orders(models.Model):
    STATUS_CHOICES = [
        ('new', 'Новый'),
        ('preparing', 'Готовится'),
        ('delivering', 'Доставляется'),
        ('completed', 'Выполнен'),
        ('cancelled', 'Отменён'),
    ]

    user = models.ForeignKey(
        Users,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='orders',
        verbose_name='Пользователь'
    )
    customer_name = models.CharField(max_length=200, verbose_name='Имя клиента')
    phone = models.CharField(max_length=20, verbose_name='Телефон')
    address = models.CharField(max_length=500, verbose_name='Адрес доставки')
    comment = models.TextField(blank=True, verbose_name='Комментарий')
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='new',
        verbose_name='Статус'
    )
    is_paid = models.BooleanField(default=False, verbose_name='Оплачен')
    total_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Итоговая сумма')
    created_at = models.DateTimeField(default=timezone.now, verbose_name='Дата заказа')

    class Meta:
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'
        ordering = ['-created_at']

    def __str__(self):
        return f'Заказ №{self.pk} от {self.customer_name}'

    def get_absolute_url(self):
        return reverse('main:order-detail', kwargs={'pk': self.pk})


class OrderItems(models.Model):
    order = models.ForeignKey(
        Orders,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name='Заказ'
    )
    dish_name = models.CharField(max_length=203, verbose_name='Название блюда')
    dish_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Цена на момент заказа')
    quantity = models.IntegerField(verbose_name='Количество')

    class Meta:
        verbose_name = 'Позиция заказа'
        verbose_name_plural = 'Позиции заказа'

    def __str__(self):
        return f'{self.dish_name} x{self.quantity}'

    def get_total(self):
        return self.dish_price * self.quantity