from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db.models import Count, F, ProtectedError, Q
from django.shortcuts import redirect
from django.utils.dateparse import parse_date
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    TemplateView,
    UpdateView,
)

from .forms import CategoryForm, ProductForm, StockMovementForm, SupplierForm
from .models import Category, Product, StockMovement, Supplier


def get_positive_integer_filter(value):
    return value if value and value.isdecimal() and int(value) > 0 else None


class SuccessMessageMixin:
    success_message = 'Operación realizada correctamente.'

    def form_valid(self, form):
        messages.success(self.request, self.success_message)
        return super().form_valid(form)


class ProtectedDeleteMixin:
    protected_error_message = 'No se puede eliminar porque tiene registros relacionados.'

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        try:
            self.object.delete()
        except ProtectedError:
            messages.error(request, self.protected_error_message)
            return redirect(self.success_url)
        messages.success(request, self.success_message)
        return redirect(self.success_url)


class DashboardView(TemplateView):
    template_name = 'inventory/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        low_stock_products = Product.objects.filter(current_stock__lte=F('minimum_stock'))
        context.update(
            {
                'total_products': Product.objects.count(),
                'total_categories': Category.objects.count(),
                'total_suppliers': Supplier.objects.count(),
                'total_movements': StockMovement.objects.count(),
                'low_stock_count': low_stock_products.count(),
                'latest_movements': StockMovement.objects.select_related('product')[:5],
                'low_stock_products': low_stock_products.select_related('category', 'supplier')[:8],
            }
        )
        return context


class ProductListView(ListView):
    model = Product
    template_name = 'inventory/product_list.html'
    context_object_name = 'products'

    def get_queryset(self):
        queryset = Product.objects.select_related('category', 'supplier')
        search = self.request.GET.get('q', '').strip()
        category = get_positive_integer_filter(self.request.GET.get('category'))
        supplier = get_positive_integer_filter(self.request.GET.get('supplier'))
        stock = self.request.GET.get('stock')

        if search:
            queryset = queryset.filter(
                Q(name__icontains=search)
                | Q(sku__icontains=search)
                | Q(description__icontains=search)
            )
        if category:
            queryset = queryset.filter(category_id=category)
        if supplier:
            queryset = queryset.filter(supplier_id=supplier)
        if stock == 'low':
            queryset = queryset.filter(current_stock__lte=F('minimum_stock'))
        elif stock == 'ok':
            queryset = queryset.filter(current_stock__gt=F('minimum_stock'))
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                'categories': Category.objects.all(),
                'suppliers': Supplier.objects.all(),
                'filters': {
                    'q': self.request.GET.get('q', ''),
                    'category': self.request.GET.get('category', ''),
                    'supplier': self.request.GET.get('supplier', ''),
                    'stock': self.request.GET.get('stock', ''),
                },
            }
        )
        return context


class ProductDetailView(DetailView):
    model = Product
    template_name = 'inventory/product_detail.html'
    context_object_name = 'product'

    def get_queryset(self):
        return Product.objects.select_related('category', 'supplier').prefetch_related('movements')


class ProductCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Product
    form_class = ProductForm
    template_name = 'inventory/product_form.html'
    success_url = reverse_lazy('inventory:product_list')
    success_message = 'Producto creado correctamente.'


class ProductUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Product
    form_class = ProductForm
    template_name = 'inventory/product_form.html'
    success_url = reverse_lazy('inventory:product_list')
    success_message = 'Producto actualizado correctamente.'


class ProductDeleteView(LoginRequiredMixin, ProtectedDeleteMixin, DeleteView):
    model = Product
    template_name = 'inventory/product_confirm_delete.html'
    success_url = reverse_lazy('inventory:product_list')
    success_message = 'Producto eliminado correctamente.'
    protected_error_message = 'No se puede eliminar un producto con movimientos de stock asociados.'


class CategoryListView(ListView):
    model = Category
    template_name = 'inventory/category_list.html'
    context_object_name = 'categories'

    def get_queryset(self):
        return Category.objects.annotate(product_count=Count('products'))


class CategoryCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Category
    form_class = CategoryForm
    template_name = 'inventory/category_form.html'
    success_url = reverse_lazy('inventory:category_list')
    success_message = 'Categoría creada correctamente.'


class CategoryUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Category
    form_class = CategoryForm
    template_name = 'inventory/category_form.html'
    success_url = reverse_lazy('inventory:category_list')
    success_message = 'Categoría actualizada correctamente.'


class CategoryDeleteView(LoginRequiredMixin, ProtectedDeleteMixin, DeleteView):
    model = Category
    template_name = 'inventory/category_confirm_delete.html'
    success_url = reverse_lazy('inventory:category_list')
    success_message = 'Categoría eliminada correctamente.'
    protected_error_message = 'No se puede eliminar una categoría con productos asociados.'


class SupplierListView(ListView):
    model = Supplier
    template_name = 'inventory/supplier_list.html'
    context_object_name = 'suppliers'

    def get_queryset(self):
        return Supplier.objects.annotate(product_count=Count('products'))


class SupplierCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Supplier
    form_class = SupplierForm
    template_name = 'inventory/supplier_form.html'
    success_url = reverse_lazy('inventory:supplier_list')
    success_message = 'Proveedor creado correctamente.'


class SupplierUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = Supplier
    form_class = SupplierForm
    template_name = 'inventory/supplier_form.html'
    success_url = reverse_lazy('inventory:supplier_list')
    success_message = 'Proveedor actualizado correctamente.'


class SupplierDeleteView(LoginRequiredMixin, ProtectedDeleteMixin, DeleteView):
    model = Supplier
    template_name = 'inventory/supplier_confirm_delete.html'
    success_url = reverse_lazy('inventory:supplier_list')
    success_message = 'Proveedor eliminado correctamente.'
    protected_error_message = 'No se puede eliminar un proveedor con productos asociados.'


class StockMovementListView(ListView):
    model = StockMovement
    template_name = 'inventory/movement_list.html'
    context_object_name = 'movements'

    def get_queryset(self):
        queryset = StockMovement.objects.select_related('product')
        product = get_positive_integer_filter(self.request.GET.get('product'))
        movement_type = self.request.GET.get('movement_type')
        movement_date = parse_date(self.request.GET.get('date', ''))

        if product:
            queryset = queryset.filter(product_id=product)
        if movement_type in StockMovement.MovementType.values:
            queryset = queryset.filter(movement_type=movement_type)
        if movement_date:
            queryset = queryset.filter(created_at__date=movement_date)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                'products': Product.objects.all(),
                'movement_types': StockMovement.MovementType.choices,
                'filters': {
                    'product': self.request.GET.get('product', ''),
                    'movement_type': self.request.GET.get('movement_type', ''),
                    'date': self.request.GET.get('date', ''),
                },
            }
        )
        return context


class StockMovementCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = StockMovement
    form_class = StockMovementForm
    template_name = 'inventory/movement_form.html'
    success_url = reverse_lazy('inventory:movement_list')
    success_message = 'Movimiento registrado correctamente.'


class StockMovementDeleteView(LoginRequiredMixin, DeleteView):
    model = StockMovement
    template_name = 'inventory/movement_confirm_delete.html'
    success_url = reverse_lazy('inventory:movement_list')

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        try:
            self.object.delete()
        except ValidationError as exc:
            messages.error(request, exc.message if hasattr(exc, 'message') else exc.messages[0])
            return redirect('inventory:movement_list')
        messages.success(request, 'Movimiento eliminado y stock revertido correctamente.')
        return redirect(self.success_url)
