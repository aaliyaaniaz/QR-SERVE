from django.db import models

# Create your models here.
class User(models.Model):
    name = models.CharField(max_length=200)
    password = models.CharField(max_length=20)
    phone = models.IntegerField(unique=True)

    def __str__(self):
        return self.name
    

class Carousel(models.Model):
    name = models.CharField(max_length=10)
    img = models.ImageField(upload_to='carousels/')

    def __str__(self):
        return self.name

class Food(models.Model):
    title = models.CharField(max_length=60)
    details = models.CharField(max_length=200, null=True, blank=True)
    img = models.ImageField(upload_to=f'foods/') 
 
    def __str__(self):
        return self.title

class Portion(models.Model):
    food = models.ForeignKey(Food, on_delete=models.CASCADE)
    name = models.CharField(max_length=50)
    price = models.IntegerField()
 
    def __str__(self):
        return f"{self.food.title} | {self.name}"


class Cart(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    portions = models.ManyToManyField(
        Portion, through='CartItem', related_name='carts'
    )
    def portion_names(self):
        txt = ""
        for portion in self.portions.all():
            txt += f"{portion.food.title}({portion.name}), "  
        return txt
    portion_names.short_description = 'Portions'

    def __str__(self):
        return self.user.name


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    portion = models.ForeignKey(Portion, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.cart.user.name} | {self.portion.name} | Qty: {self.quantity}"

    def total_price(self):
        return self.portion.price * self.quantity


class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    created_at = models.DateTimeField(auto_now_add=True)
    is_served = models.BooleanField(default=False)  
     
    def __str__(self):
        return self.user.name

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    portion = models.ForeignKey(Portion, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.portion.name} (x{self.quantity})"

    def total_price(self):
        return self.portion.price * self.quantity
   
class Review(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    food = models.ForeignKey(Food, on_delete=models.CASCADE)
    rating = models.IntegerField(default=5)
    review = models.TextField()
    pic = models.ImageField(upload_to='review_pics/')

    def __str__(self):
        return f"{self.user.name}"

