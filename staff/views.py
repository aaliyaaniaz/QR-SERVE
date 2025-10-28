from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.contrib import messages
from django.conf import settings
from app.models import *
from .models import *


# Authentication
def login(requests):
    if 'staff' in requests.session:
        return redirect('staff_dashboard')
    
    if requests.method == 'POST':
        user_id = requests.POST.get('user_id')
        password = requests.POST.get('password')
        staff = Staff.objects.filter(user_id=user_id).exists()
        if not staff:
            messages.warning(requests,'INVALID ID')
            return redirect('login_staff')
        elif password != (Staff.objects.get(user_id=user_id)).password:
            messages.warning(requests,'INCORRECT PASSWORD')
            return redirect('login_staff')
        else:
            staff = Staff.objects.get(user_id=user_id)
            requests.session['staff'] = staff.user_id
            StaffAttendance.objects.create(staff=staff, action='login')
        return redirect('staff_dashboard')

    return render(requests, "staff/login.html")

def logout(requests):
    try:
        user_id = requests.session['staff']
        staff = Staff.objects.filter(user_id=user_id)
        StaffAttendance.objects.create(staff=staff, action='login')
        del requests.session['staff']
    except:
        pass
    return redirect('login_staff')
    
def staff_dashboard(requests):
    if not 'staff' in requests.session:
        messages.warning(requests, 'You Need To Login')
        return redirect('login_staff')
    
    user_id = requests.session['staff']
    staff = Staff.objects.filter(user_id=user_id)

    orders = Order.objects.all()[::-1]
    context = {
        'staff': staff,
        'orders': orders,
    }
    return render(requests, 'staff/staff_dashboard.html', context)
    
def serve_order(requests):
    if not requests.method =='POST': return

    if not 'staff' in requests.session:
        messages.warning(requests, 'You Need To Login')
        return redirect('login_staff')

    user_id = requests.POST.get('user_id')
    order_id = requests.POST.get('order_id')
    user = User.objects.get(id=user_id)
    try:
        order = get_object_or_404(Order, id=order_id, user=user)
    except Exception as e:
        messages.warning(requests, e)
        return redirect("staff_dashboard")
    order.is_served = True
    order.save()
    
    messages.success(requests, f"Order #{order_id} Is Served")
    return redirect("staff_dashboard")

def view_order(requests, user_id, order_id):
    if not 'staff' in requests.session:
        messages.warning(requests, 'You Need To Login')
        return redirect('login_staff')
    
    user = User.objects.get(id=user_id)
    try:
        order = get_object_or_404(Order, id=order_id, user=user)
    except Exception as e:
        messages.warning(requests, e)
        return redirect("staff_dashboard")
    
    total_cost = sum(item.total_price() for item in order.items.all()[::-1])
    return render(requests, "order_details.html", {"order": order, "total_cost": total_cost})


@csrf_exempt
def add_food(requests):
    if not 'staff' in requests.session:
        messages.warning('You Need To Login')
        return redirect('login_staff')
    
    if requests.method == 'POST':
        try:
            # Get Food data
            title = requests.POST.get('title')
            details = requests.POST.get('details', '')
            img = requests.FILES.get('img')

            # Create Food instance
            food = Food.objects.create(title=title, details=details, img=img)

            # Get Portion data
            portion_names = requests.POST.getlist('portion_name[]')
            portion_prices = requests.POST.getlist('portion_price[]')

            # Create Portion instances
            for name, price in zip(portion_names, portion_prices):
                Portion.objects.create(food=food, name=name, price=int(price))

            return JsonResponse({'success': True, 'message': 'Food added successfully!'})

        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)})
    
    return JsonResponse({'success': False, 'message': 'Invalid requests method.'})



def add_carousel(requests):
    if not 'staff' in requests.session:
        messages.warning('You Need To Login')
        return redirect('login_staff')
    
    if requests.method == 'POST':
        try:
            name = requests.POST.get('name')
            img = requests.FILES.get('img')

            carousel = Carousel.objects.create(name=name, img=img)
            carousel.save()
            messages.success(requests, 'Carousel saved successfull')
        except Exception as e:
            messages.warning(requests, e)

        return redirect("staff_dashboard")
    
