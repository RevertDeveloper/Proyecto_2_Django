from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models, transaction
from django.db.models import F


class TimestampedModel(models.Model):
    created_at = models.DateTimeField('fecha de creación', auto_now_add=True)
    updated_at = models.DateTimeField('fecha de actualización', auto_now=True)

    class Meta:
        abstract = True


class Category(TimestampedModel):
    name = models.CharField('nombre', max_length=120, unique=True)
    description = models.TextField('descripción', blank=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'categoría'
        verbose_name_plural = 'categorías'

    def __str__(self):
        return self.name


class Supplier(TimestampedModel):
    name = models.CharField('nombre', max_length=160, unique=True)
    contact_name = models.CharField('persona de contacto', max_length=160, blank=True)
    email = models.EmailField('email', blank=True)
    phone = models.CharField('teléfono', max_length=40, blank=True)
    address = models.TextField('dirección', blank=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'proveedor'
        verbose_name_plural = 'proveedores'

    def __str__(self):
        return self.name


class Product(TimestampedModel):
    name = models.CharField('nombre', max_length=160)
    sku = models.CharField('SKU', max_length=60, unique=True)
    description = models.TextField('descripción', blank=True)
    category = models.ForeignKey(
        Category,
        verbose_name='categoría',
        on_delete=models.PROTECT,
        related_name='products',
    )
    supplier = models.ForeignKey(
        Supplier,
        verbose_name='proveedor',
        on_delete=models.PROTECT,
        related_name='products',
    )
    unit_price = models.DecimalField(
        'precio unitario',
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    current_stock = models.PositiveIntegerField('stock actual', default=0)
    minimum_stock = models.PositiveIntegerField('stock mínimo', default=0)
    is_active = models.BooleanField('activo', default=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'producto'
        verbose_name_plural = 'productos'

    def __str__(self):
        return f'{self.name} ({self.sku})'

    @property
    def is_low_stock(self):
        return self.current_stock <= self.minimum_stock


class StockMovement(models.Model):
    class MovementType(models.TextChoices):
        IN = 'IN', 'Entrada'
        OUT = 'OUT', 'Salida'

    product = models.ForeignKey(
        Product,
        verbose_name='producto',
        on_delete=models.PROTECT,
        related_name='movements',
    )
    movement_type = models.CharField(
        'tipo',
        max_length=3,
        choices=MovementType.choices,
    )
    quantity = models.PositiveIntegerField('cantidad', validators=[MinValueValidator(1)])
    notes = models.TextField('notas', blank=True)
    created_at = models.DateTimeField('fecha del movimiento', auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'movimiento de stock'
        verbose_name_plural = 'movimientos de stock'

    def __str__(self):
        return f'{self.get_movement_type_display()} de {self.quantity} - {self.product}'

    def clean(self):
        super().clean()
        if self.quantity is not None and self.quantity <= 0:
            raise ValidationError({'quantity': 'La cantidad debe ser mayor que cero.'})
        if (
            self.product_id
            and self.movement_type == self.MovementType.OUT
            and self.quantity
            and self.product.current_stock < self.quantity
        ):
            raise ValidationError(
                {'quantity': 'No hay stock suficiente para registrar esta salida.'}
            )

    def save(self, *args, **kwargs):
        if self.pk:
            return super().save(*args, **kwargs)

        with transaction.atomic():
            product = Product.objects.select_for_update().get(pk=self.product_id)
            if self.movement_type == self.MovementType.OUT and product.current_stock < self.quantity:
                raise ValidationError(
                    {'quantity': 'No hay stock suficiente para registrar esta salida.'}
                )

            delta = self.quantity if self.movement_type == self.MovementType.IN else -self.quantity
            Product.objects.filter(pk=product.pk).update(current_stock=F('current_stock') + delta)
            super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        with transaction.atomic():
            product = Product.objects.select_for_update().get(pk=self.product_id)
            if self.movement_type == self.MovementType.IN:
                if product.current_stock < self.quantity:
                    raise ValidationError(
                        'No se puede eliminar esta entrada porque dejaría el stock en negativo.'
                    )
                delta = -self.quantity
            else:
                delta = self.quantity
            Product.objects.filter(pk=product.pk).update(current_stock=F('current_stock') + delta)
            return super().delete(*args, **kwargs)
