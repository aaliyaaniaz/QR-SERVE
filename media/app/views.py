# © https://github.com/MrMKN
# Full Stacked By Mr MKN

from django.shortcuts import get_object_or_404, redirect, render
from django.conf import settings
from django.contrib import messages
from .models import *
import stripe


def home(requests):
    context = {}
    if 'user' in requests.session:
        phone = requests.session['user']
        user = User.objects.get(phone=phone)
        context['user'] = user
        try:
            cart = get_object_or_404(Cart, user=user)
            context['cart_count'] = len(cart.items.all())
        except:
            pass
        
    context['carousels'] = Carousel.objects.all()[::-1]

    foods = Food.objects.all()[::-1]
    food_array = []
    for food in foods:
        portions = Portion.objects.filter(food=food)
        food_data = {'food': food, 'portions': portions}
        food_array.append(food_data)

    context['foods'] = food_array[:8]
    return render(requests, 'home.html', context)

def review(requests):
    if not 'user' in requests.session:
        messages.warning(requests,'YOU NEED TO LOGIN BEFOR DO THIS!')
        return redirect('login')
    
    phone = requests.session['user']
    user = User.objects.get(phone=phone)
    if requests.method == 'POST':
        try:
            rating = requests.POST.get('rating')
            review = requests.POST.get('review')
            pic = requests.FILES.get('pic')
            food = Food.objects.get(id=int(requests.POST.get('food')))
            data = Review(user=user, food=food, rating=rating, review=review, pic=pic)
            data.save()
            messages.success(requests, 'your review added successfull')
            return redirect('review')
        except:
            messages.warning(requests, "you cant add review. you're not buyed any foods")
            return redirect('review')
        
    foods = Food.objects.all().order_by('-id')
    reviews = Review.objects.all().order_by('-id')
    return render(requests, 'review.html', {'foods': foods, 'reviews': reviews})

def about(requests):
    return render(requests, 'about.html', {})

def foods(requests):
    context = {}
    if 'user' in requests.session:
        phone = requests.session['user']
        user = User.objects.get(phone=phone)
        context['user'] = user

    if requests.method =='POST':
        query = requests.POST.get("query")
        if query:  
            foods = Food.objects.filter(title__icontains=query.lower().strip())
            food_array = []
            for food in foods:
                portions = Portion.objects.filter(food=food)
                food_data = {'food': food, 'portions': portions}
                food_array.append(food_data)
            
            if not food_array:
                foods = Food.objects.all()[::-1]
                food_array = []
                for food in foods:
                    portions = Portion.objects.filter(food=food)
                    food_data = {'food': food, 'portions': portions}
                    food_array.append(food_data)
                messages.warning(requests, f'{query} is finished. so kindly check our new menues.')
            context['foods'] = food_array
            return render(requests, 'foods.html', context)
        
    foods = Food.objects.all()[::-1]
    food_array = []
    for food in foods:
        portions = Portion.objects.filter(food=food)
        food_data = {'food': food, 'portions': portions}
        food_array.append(food_data)

    context['foods'] = food_array
    return render(requests, 'foods.html', context)

def cart(requests):
    if not 'user' in requests.session:
        messages.warning(requests,'YOU NEED TO LOGIN BEFOR DO THIS!')
        return redirect('login')
    
    phone = requests.session['user']
    user = User.objects.get(phone=phone)
    try:
        cart = get_object_or_404(Cart, user=user)
        cart_items = cart.items.all()
        total_cost = sum(item.total_price() for item in cart_items)

        for item in cart_items:
            item.total_price = item.total_price() - (item.total_price() * 14 / 100) 
    except:
        messages.warning(requests, "Your cart is empty!")
        return render(requests, "cart.html", {})

    context = {
        "cart": cart,
        "items": cart_items,
        "gst": total_cost * 14 / 100,
        "total_cost": total_cost
    }
    return render(requests, "cart.html", context)


def add_cart(requests):
    if not 'user' in requests.session:
        messages.warning(requests,'YOU NEED TO LOGIN BEFOR DO THIS!')
        return redirect('login')
    
    if requests.method =='POST':
        phone = requests.session['user']
        user = User.objects.get(phone=phone)

        portion_id = requests.POST.get("portion_id")
        quantity = int(requests.POST.get("qty"))

        cart, created = Cart.objects.get_or_create(user=user)
        portion = get_object_or_404(Portion, id=portion_id)

        # Add or update CartItem
        cart_item, created = CartItem.objects.get_or_create(cart=cart, portion=portion)
        cart_item.quantity += quantity 
        cart_item.save()

    return redirect("home")  

def submit_cart(requests):
    if not 'user' in requests.session:
        messages.warning(requests,'YOU NEED TO LOGIN BEFOR DO THIS!')
        return redirect('login')
    
    if requests.method =='POST':
        phone = requests.session['user']
        user = User.objects.get(phone=phone)

        cart = get_object_or_404(Cart, user=user)
        cart_items = cart.items.all()

        if not cart_items:
            messages.error(requests, "Your cart is empty!")
            return redirect("cart")

        if not settings.BYPASS_PAYMENT:
            stripe.api_key = settings.STRIPE_SECRET_KEY
            line_items = []
            for item in cart_items:
                line_items.append({
                    'price_data': {
                        'currency': 'inr',
                        'product_data': {
                            'name': f"{item.portion.food.title} (x{item.quantity})"
                        },
                        'unit_amount': int(item.portion.price * 100),  # Price in paise
                    },
                    'quantity': item.quantity,
                })

            # Create a Stripe Checkout Session
            try:
                checkout_session = stripe.checkout.Session.create(
                    payment_method_types=['card'],  # Add payment methods
                    line_items=line_items,
                    mode='payment',
                    billing_address_collection='required',  # Force billing address
                    success_url=requests.build_absolute_uri('/verify_order/') + '?status=success',
                    cancel_url=requests.build_absolute_uri('/verify_order/') + '?status=cancel',
                )
            except Exception as e:
                messages.error(requests, f"Stripe Error: {e}")
                return redirect('cart')
        else:
            return redirect(requests.build_absolute_uri('/verify_order/') + '?status=success')

        return redirect(checkout_session.url, code=303)
    
def delete_cart(requests):
    if not 'user' in requests.session:
        messages.warning(requests,'YOU NEED TO LOGIN BEFOR DO THIS!')
        return redirect('login')
    
    user = User.objects.get(phone=requests.session['user'])
    cart = get_object_or_404(Cart, user=user)
    cart.items.all().delete()
    messages.success(requests, "Your cart was deleted")
    return redirect('cart')

def verify_order(requests):
    if not 'user' in requests.session:
        messages.warning(requests,'YOU NEED TO LOGIN BEFOR DO THIS!')
        return redirect('login')
    
    status = requests.GET.get('status') 
    phone = requests.session['user']
    user = User.objects.get(phone=phone)
    cart = get_object_or_404(Cart, user=user)
    cart_items = cart.items.all()

    if status == 'success':
        # Create a new order
        order = Order.objects.create(user=user)
        for cart_item in cart_items:
            OrderItem.objects.create(
                order=order,
                portion=cart_item.portion,
                quantity=cart_item.quantity
            )

        cart.items.all().delete()
        messages.success(requests, f"Your order #{order.id} has been placed ✅")
        return redirect("order_details", order_id=order.id)
    elif status == 'cancel':
        cart.items.all().delete()
        messages.warning(requests, "Your Order was cancelled")
        return redirect('cart')
    else:
        messages.error(requests, "Something went wrong. Please contact support.")
        return redirect('cart')
   

def order_details(requests, order_id):
    if not 'user' in requests.session:
        messages.warning(requests,'YOU NEED TO LOGIN BEFOR DO THIS!')
        return redirect('login')
    
    phone = requests.session['user']
    user = User.objects.get(phone=phone)
    try:
        order = get_object_or_404(Order, id=order_id, user=user)
    except:
        messages.warning(requests,'ITS NOT YOU!')
        return redirect("cart")
    
    total_cost = sum(item.total_price() for item in order.items.all()[::-1])
    return render(requests, "order_details.html", {"order": order, "total_cost": total_cost})


def order_list(requests):
    if not 'user' in requests.session:
        messages.warning(requests,'YOU NEED TO LOGIN BEFOR DO THIS!')
        return redirect('login')
    
    phone = requests.session['user']
    user = User.objects.get(phone=phone)
    orders = Order.objects.filter(user=user)[::-1]
    return render(requests, "order_list.html", {"orders": orders})


def serve_order(requests):
    if not requests.method =='POST': return

    if not 'user' in requests.session:
        messages.warning(requests,'YOU NEED TO LOGIN BEFOR DO THIS!')
        return redirect('login')
    
    order_id = requests.POST.get('order_id')
    phone = requests.session['user']
    user = User.objects.get(phone=phone)
    try:
        order = get_object_or_404(Order, id=order_id, user=user)
    except:
        messages.warning(requests,'ITS NOT YOU!')
        return redirect("cart")
    order.is_served = True
    order.save()
    order.delete()

    messages.success(requests, f"Order #{order_id} has been served and removed.")
    return redirect("order_list")

# Authentication
def register(requests):
    if requests.method =='POST':
        name=requests.POST.get('name')
        phone=requests.POST.get('phone')
        password=requests.POST.get('password')
        user=User.objects.filter(phone=phone).exists()
        if user:
            messages.warning(requests,'USER ALREADY EXISTS')
            return redirect('reg')
        else:
            data=User(name=name, password=password, phone=phone)
            data.save()
            messages.success(requests,f'login to enter your account')
            return redirect('login')
    return render(requests, 'register.html', {})

def login(requests):
    if 'user' in requests.session:
        return redirect('home')
    
    if requests.method == 'POST':
        phone = requests.POST.get('phone')
        password=requests.POST.get('password')
        user=User.objects.filter(phone=phone).exists()
        if not user :
            messages.warning(requests,'INVALID PHONE NUMBER')
            return redirect('login')
        elif password != (User.objects.get(phone=phone)).password:
            messages.warning(requests,'INCORRECT PASSWORD')
            return redirect('login')
        else:
            user = User.objects.get(phone=phone)
            requests.session['user'] = user.phone
        return redirect('home')

    return render(requests, "login.html")

def logout(requests):
    try:
        del requests.session['user']
    except:
        pass
    return redirect('login')
    
