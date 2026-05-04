from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Product
from .forms import RegisterForm, ProductForm


# ─── Home / Product List ───────────────────────────────────────────────────────

def home(request):
    """
    Home page behaviour:
    - Logged-out users: see all products (seller info hidden in template).
    - Logged-in users: see two sections —
        1. Their own listings (My Listings panel)
        2. All other users' available products (Marketplace panel)
    Both sections respect search and category filters.
    """
    query = request.GET.get('q', '')
    category = request.GET.get('category', '')

    all_products = Product.objects.all()

    if query:
        all_products = all_products.filter(title__icontains=query)
    if category:
        all_products = all_products.filter(category=category)

    if request.user.is_authenticated:
        my_products = all_products.filter(seller=request.user)
        marketplace_products = all_products.exclude(seller=request.user)
    else:
        my_products = None
        marketplace_products = all_products  # shown without seller info

    context = {
        'marketplace_products': marketplace_products,
        'my_products': my_products,
        'query': query,
        'selected_category': category,
        'categories': Product.CATEGORY_CHOICES,
    }
    return render(request, 'home.html', context)


# ─── Product Detail ────────────────────────────────────────────────────────────

def product_detail(request, pk):
    """Show a single product's details. Seller contact hidden for guests."""
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'product_detail.html', {'product': product})


# ─── Add Product ──────────────────────────────────────────────────────────────

@login_required
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.seller = request.user
            product.save()
            messages.success(request, 'Product listed successfully!')
            return redirect('product_detail', pk=product.pk)
    else:
        form = ProductForm()
    return render(request, 'add_product.html', {'form': form, 'action': 'Add'})


# ─── Edit Product ─────────────────────────────────────────────────────────────

@login_required
def edit_product(request, pk):
    product = get_object_or_404(Product, pk=pk)

    if product.seller != request.user:
        messages.error(request, 'You can only edit your own listings.')
        return redirect('product_detail', pk=pk)

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product updated successfully!')
            return redirect('product_detail', pk=product.pk)
    else:
        form = ProductForm(instance=product)
    return render(request, 'add_product.html', {'form': form, 'action': 'Edit'})


# ─── Delete Product ───────────────────────────────────────────────────────────

@login_required
def delete_product(request, pk):
    product = get_object_or_404(Product, pk=pk)

    if product.seller != request.user:
        messages.error(request, 'You can only delete your own listings.')
        return redirect('product_detail', pk=pk)

    if request.method == 'POST':
        product.delete()
        messages.success(request, 'Product deleted.')
        return redirect('home')

    return render(request, 'confirm_delete.html', {'product': product})


# ─── Mark as Sold ─────────────────────────────────────────────────────────────

@login_required
def mark_sold(request, pk):
    """Toggle sold status. Only the seller can do this."""
    product = get_object_or_404(Product, pk=pk)

    if product.seller != request.user:
        messages.error(request, 'You can only mark your own products as sold.')
        return redirect('product_detail', pk=pk)

    if request.method == 'POST':
        product.is_sold = not product.is_sold
        product.save()
        status = 'sold' if product.is_sold else 'available again'
        messages.success(request, f'"{product.title}" marked as {status}.')

    return redirect('product_detail', pk=pk)


# ─── My Listings ──────────────────────────────────────────────────────────────

@login_required
def my_listings(request):
    products = Product.objects.filter(seller=request.user)
    return render(request, 'my_listings.html', {'products': products})


# ─── Authentication ───────────────────────────────────────────────────────────

def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.username}! Your account is ready.')
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            next_url = request.GET.get('next', 'home')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')
