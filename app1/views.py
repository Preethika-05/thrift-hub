from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ProductForm, RegisterForm
from .models import Product


@login_required
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)

        if form.is_valid():
            product = form.save(commit=False)
            product.seller = request.user
            product.save()
            return redirect('home')
    else:
        form = ProductForm()

    return render(request, 'add_product.html', {'form': form})


def home(request):
    products = Product.objects.select_related('seller').all()
    return render(request, 'home.html', {'products': products})


def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()

            login(request, user)
            return redirect('home')
    else:
        form = RegisterForm()

    return render(request, 'register.html', {'form': form})


def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            login(request, form.get_user())
            return redirect('home')
    else:
        form = AuthenticationForm()

    return render(request, 'login.html', {'form': form})


def user_logout(request):
    logout(request)
    return redirect('home')


@login_required
def my_products(request):
    products = Product.objects.filter(seller=request.user)
    return render(request, 'my_products.html', {'products': products})


def product_detail(request, id):
    product = get_object_or_404(Product.objects.select_related('seller'), id=id)
    return render(request, 'product_detail.html', {'product': product})


def add_to_cart(request, product_id):
    cart = request.session.get('cart', [])

    if product_id not in cart:
        cart.append(product_id)

    request.session['cart'] = cart
    return redirect('cart')


def cart(request):
    product_ids = request.session.get('cart', [])
    products = Product.objects.select_related('seller').filter(id__in=product_ids)
    return render(request, 'cart.html', {'products': products})
