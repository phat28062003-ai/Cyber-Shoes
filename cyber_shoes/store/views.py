from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Category, Product, ProductVariant, CartItem, Order, OrderItem, Feedback, ContactMessage

def get_cart_count(request):
    if not hasattr(request, 'session'):
        return 0
    if request.user.is_authenticated:
        items = CartItem.objects.filter(user=request.user)
    else:
        if not request.session.session_key:
            request.session.create()
        session_key = request.session.session_key
        items = CartItem.objects.filter(session_key=session_key)
    return sum(item.quantity for item in items)


def home(request):
    featured_products = Product.objects.filter(is_featured=True)[:8]
    if not featured_products:
        featured_products = Product.objects.all()[:8]
    context = {
        'featured_products': featured_products,
        'cart_count': get_cart_count(request)
    }
    return render(request, 'store/home.html', context)

def product_list(request):
    category_id = request.GET.get('category')
    query = request.GET.get('q')
    categories = Category.objects.all()
    products = Product.objects.all()

    if category_id:
        products = products.filter(category_id=category_id)
    if query:
        products = products.filter(name__icontains=query) | products.filter(code__icontains=query)

    context = {
        'categories': categories,
        'products': products,
        'current_category': category_id,
        'query': query,
        'cart_count': get_cart_count(request)
    }
    return render(request, 'store/product_list.html', context)

def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    variants = product.variants.all()
    context = {
        'product': product,
        'variants': variants,
        'cart_count': get_cart_count(request)
    }
    return render(request, 'store/product_detail.html', context)


def add_to_cart(request, product_id):
    if request.method == 'POST':
        variant_id = request.POST.get('variant_id')
        quantity = int(request.POST.get('quantity', 1))
        action = request.POST.get('action', 'add')

        if not variant_id:
            messages.error(request, 'Vui lòng chọn size và màu sắc.')
            return redirect('product_detail', pk=product_id)

        variant = get_object_or_404(ProductVariant, pk=variant_id)

        if variant.stock < quantity:
            messages.error(request, f'Số lượng tồn kho không đủ (Chỉ còn {variant.stock}).')
            return redirect('product_detail', pk=product_id)

        if request.user.is_authenticated:
            cart_item, created = CartItem.objects.get_or_create(user=request.user, variant=variant)
            if not created:
                cart_item.quantity += quantity
                cart_item.save()
            else:
                cart_item.quantity = quantity
                cart_item.save()
        else:
            if not request.session.session_key:
                request.session.create()
            session_key = request.session.session_key
            cart_item, created = CartItem.objects.get_or_create(session_key=session_key, variant=variant)
            if not created:
                cart_item.quantity += quantity
                cart_item.save()
            else:
                cart_item.quantity = quantity
                cart_item.save()

        messages.success(request, 'Đã thêm sản phẩm vào giỏ hàng thành công!')
        if action == 'buy_now':
            return redirect('cart_detail')
        return redirect('product_detail', pk=product_id)
    return redirect('home')

def cart_detail(request):
    if not hasattr(request, 'session'):
        return render(request, 'store/cart_detail.html', {'cart_items': [], 'total_amount': 0, 'cart_count': 0})
    if request.user.is_authenticated:
        cart_items = CartItem.objects.filter(user=request.user)
    else:
        if not request.session.session_key:
            request.session.create()
        session_key = request.session.session_key
        cart_items = CartItem.objects.filter(session_key=session_key)

    total_amount = sum(item.subtotal() for item in cart_items)
    context = {
        'cart_items': cart_items,
        'total_amount': total_amount,
        'cart_count': sum(item.quantity for item in cart_items)
    }
    return render(request, 'store/cart_detail.html', context)


def update_cart(request, item_id):
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        cart_item = get_object_or_404(CartItem, pk=item_id)
        if quantity > 0:
            if cart_item.variant.stock < quantity:
                messages.error(request, 'Số lượng vượt quá tồn kho.')
            else:
                cart_item.quantity = quantity
                cart_item.save()
                messages.success(request, 'Đã cập nhật giỏ hàng.')
        else:
            cart_item.delete()
    return redirect('cart_detail')

def remove_from_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, pk=item_id)
    cart_item.delete()
    messages.success(request, 'Đã xóa sản phẩm khỏi giỏ hàng.')
    return redirect('cart_detail')

def checkout(request):
    if request.method == 'POST':
        if request.user.is_authenticated:
            cart_items = CartItem.objects.filter(user=request.user)
        else:
            if not request.session.session_key:
                request.session.create()
            session_key = request.session.session_key
            cart_items = CartItem.objects.filter(session_key=session_key)

        if not cart_items:
            messages.error(request, 'Giỏ hàng của bạn đang trống.')
def payment_gateway(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    if request.method == 'POST':
        order.status = 'PAID'
        order.save()
        messages.success(request, 'Thanh toán năng lượng lượng tử thành công!')
        return redirect('order_success', order_id=order.id)
    context = {
        'order': order,
        'cart_count': get_cart_count(request)
    }
    return render(request, 'store/payment_gateway.html', context)

@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    context = {
        'orders': orders,
        'cart_count': get_cart_count(request)
    }
    return render(request, 'store/order_history.html', context)

def track_order(request):
    order = None
    order_id = request.GET.get('order_id')
    if order_id:
        clean_id = order_id.replace('#TP', '').strip()
        try:
            order = Order.objects.get(pk=clean_id)
        except Order.DoesNotExist:
            messages.error(request, 'Không tìm thấy mã đơn hàng trên trạm không gian.')
    context = {
        'order': order,
        'order_id': order_id,
        'cart_count': get_cart_count(request)
    }
    return render(request, 'store/track_order.html', context)

def checkout(request):
    if request.method == 'POST':
        if request.user.is_authenticated:
            cart_items = CartItem.objects.filter(user=request.user)
        else:
            if not request.session.session_key:
                request.session.create()
            session_key = request.session.session_key
            cart_items = CartItem.objects.filter(session_key=session_key)

        if not cart_items:
            messages.error(request, 'Giỏ hàng của bạn đang trống.')
            return redirect('cart_detail')

        full_name = request.POST.get('full_name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        payment_method = request.POST.get('payment_method', 'COD')

        total_amount = sum(item.subtotal() for item in cart_items)

        order = Order.objects.create(
            user=request.user if request.user.is_authenticated else None,
            full_name=full_name,
            phone=phone,
            address=address,
            payment_method=payment_method,
            total_amount=total_amount,
            status='PENDING'
        )

        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                variant=item.variant,
                price=item.variant.product.price,
                quantity=item.quantity
            )
            item.variant.stock -= item.quantity
            item.variant.save()

        cart_items.delete()

        if payment_method in ['NEON_PAY', 'CRYPTO']:
            return redirect('payment_gateway', order_id=order.id)

        return redirect('order_success', order_id=order.id)
    return redirect('cart_detail')


def order_success(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    context = {
        'order': order,
        'cart_count': get_cart_count(request)
    }
    return render(request, 'store/order_success.html', context)

def feedback_view(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        topic = request.POST.get('topic')
        content = request.POST.get('content')
        Feedback.objects.create(
            user=request.user if request.user.is_authenticated else None,
            name=name,
            topic=topic,
            content=content,
            is_approved=True
        )
        messages.success(request, 'Đóng góp của bạn đã được ghi nhận và hiển thị lên bảng cộng đồng!')
        return redirect('feedback')

    feedbacks = Feedback.objects.filter(is_approved=True).order_by('-created_at')
    context = {
        'feedbacks': feedbacks,
        'cart_count': get_cart_count(request)
    }
    return render(request, 'store/feedback.html', context)

def contact_view(request):
    from django.core.mail import send_mail
    from django.conf import settings


    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message_text = request.POST.get('message')
        ContactMessage.objects.create(
            name=name,
            email=email,
            subject=subject,
            message=message_text
        )
        messages.success(request, 'Tin nhắn liên hệ của bạn đã được gửi tới trạm thành công!')
        # Gửi email về cho admin (phat29062003@gmail.com)
        try:
            email_subject = f"[Cyber Shoes Contact] {subject} - từ {name}"
            email_body = f"""
Bạn nhận được một tin nhắn liên hệ mới từ website Cyber Shoes:

- Họ và tên: {name}
- Email khách hàng: {email}
- Tiêu đề: {subject}
- Nội dung tin nhắn:
{message_text}

---
Hệ thống quản lý Trạm Không Gian Cyber Shoes
"""
            send_mail(
                subject=email_subject,
                message=email_body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[getattr(settings, 'ADMIN_EMAIL', 'phat29062003@gmail.com')],
                fail_silently=False,
            )
        except Exception as e:
            print(f"Error sending contact email: {e}")


        return redirect('contact')

    context = {
        'cart_count': get_cart_count(request)
    }
    return render(request, 'store/contact.html', context)

def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Đăng ký tài khoản thành công!')
            return redirect('home')
    else:
        form = UserCreationForm()
    context = {
        'form': form,
        'cart_count': get_cart_count(request)
    }
    return render(request, 'store/register.html', context)

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, 'Đăng nhập thành công vào trạm!')
            next_url = request.GET.get('next') or request.POST.get('next')
            if next_url:
                return redirect(next_url)
            return redirect('home')
    else:
        form = AuthenticationForm()
    context = {
        'form': form,
        'cart_count': get_cart_count(request)
    }
    return render(request, 'store/login.html', context)

