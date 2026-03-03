from django.db import models

class Roles(models.Model):
    name = models.CharField(max_length=100)
    permissions = models.TextField()
    description = models.TextField()

class Users(models.Model):
    phone = models.CharField(max_length=20, unique=True)
    password = models.CharField(max_length=128)
    email = models.EmailField(blank=True, null=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    role = models.ForeignKey(Roles, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

class Categories(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

class Promotions(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)

class Dishes(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, дdecimal_places=2)
    weight = models.IntegerField()
    image = models.ImageField(upload_to='dishes/', blank=True, null=True)
    is_available = models.BooleanField(default=True)
    category = models.ForeignKey(Categories, on_delete=models.CASCADE)
    feature = models.CharField(max_length=100, blank=True)
    promotion = models.ForeignKey(Promotions, on_delete=models.SET_NULL, null=True, blank=True)

class Ingredients(models.Model):
    name = models.CharField(max_length=200)
    unit = models.CharField(max_length=50)
    stock_quantity = models.DecimalField(max_digits=10, decimal_places=2)
    expiration_date = models.DateField()

class DishIngredients(models.Model):
    dish = models.ForeignKey(Dishes, on_delete=models.CASCADE)
    ingredient = models.ForeignKey(Ingredients, on_delete=models.CASCADE)
    quantity_required = models.DecimalField(max_digits=10, decimal_places=2)

class Orders(models.Model):
    STATUS_CHOICES = [
        ('new', 'Новый'),
        ('preparing', 'Готовится'),
        ('delivering', 'Доставляется'),
        ('completed', 'Выполнен'),
    ]
    user = models.ForeignKey(Users, on_delete=models.SET_NULL, null=True, blank=True)
    address = models.CharField(max_length=500)
    comment = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    is_paid = models.BooleanField(default=False)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

class OrderItems(models.Model):
    order = models.ForeignKey(Orders, on_delete=models.CASCADE)
    dish = models.ForeignKey(Dishes, on_delete=models.CASCADE)
    quantity = models.IntegerField()


