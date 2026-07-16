from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.db.models import F
from django.test import TestCase
from django.urls import reverse

from .models import Category, Product, StockMovement, Supplier


class InventoryTestCase(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name='Electrónica')
        self.supplier = Supplier.objects.create(name='TecnoMarket')
        self.product = Product.objects.create(
            name='Teclado inalámbrico',
            sku='TEC-001',
            category=self.category,
            supplier=self.supplier,
            unit_price='29.90',
            current_stock=10,
            minimum_stock=5,
        )
        self.user = get_user_model().objects.create_user(
            username='gestor',
        )

    def test_create_product_successfully(self):
        product = Product.objects.get(sku='TEC-001')
        self.assertEqual(product.name, 'Teclado inalámbrico')
        self.assertEqual(product.current_stock, 10)

    def test_low_stock_detection(self):
        self.product.current_stock = 5
        self.assertTrue(self.product.is_low_stock)

    def test_stock_in_movement_increases_stock(self):
        StockMovement.objects.create(
            product=self.product,
            movement_type=StockMovement.MovementType.IN,
            quantity=4,
        )
        self.product.refresh_from_db()
        self.assertEqual(self.product.current_stock, 14)

    def test_stock_out_movement_reduces_stock(self):
        StockMovement.objects.create(
            product=self.product,
            movement_type=StockMovement.MovementType.OUT,
            quantity=3,
        )
        self.product.refresh_from_db()
        self.assertEqual(self.product.current_stock, 7)

    def test_stock_out_uses_current_database_stock_not_stale_instance(self):
        product = Product.objects.create(
            name='Cable de prueba',
            sku='TEC-STALE',
            category=self.category,
            supplier=self.supplier,
            unit_price='5.00',
            current_stock=0,
            minimum_stock=0,
        )
        StockMovement.objects.create(
            product=product,
            movement_type=StockMovement.MovementType.IN,
            quantity=3,
        )
        StockMovement.objects.create(
            product=product,
            movement_type=StockMovement.MovementType.OUT,
            quantity=2,
        )
        product.refresh_from_db()
        self.assertEqual(product.current_stock, 1)

    def test_stock_out_with_insufficient_stock_is_blocked(self):
        with self.assertRaises(ValidationError):
            StockMovement.objects.create(
                product=self.product,
                movement_type=StockMovement.MovementType.OUT,
                quantity=99,
            )

    def test_movement_is_immutable_after_creation(self):
        movement = StockMovement.objects.create(
            product=self.product,
            movement_type=StockMovement.MovementType.IN,
            quantity=2,
        )
        movement.notes = 'No debe cambiarse'
        with self.assertRaises(ValidationError):
            movement.save()

    def test_database_rejects_negative_product_price(self):
        with self.assertRaises(IntegrityError):
            Product.objects.filter(pk=self.product.pk).update(unit_price=-1)

    def test_invalid_movement_type_is_rejected(self):
        with self.assertRaises(ValidationError):
            StockMovement.objects.create(
                product=self.product,
                movement_type='INVALID',
                quantity=1,
            )

    def test_write_pages_require_login(self):
        response = self.client.get(reverse('inventory:product_create'))
        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('inventory:product_create')}",
        )

    def test_authenticated_user_can_access_write_page(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('inventory:product_create'))
        self.assertEqual(response.status_code, 200)

    def test_invalid_filter_values_do_not_raise_server_errors(self):
        product_response = self.client.get(
            reverse('inventory:product_list'),
            {'category': 'invalid', 'supplier': '-1'},
        )
        movement_response = self.client.get(
            reverse('inventory:movement_list'),
            {'product': 'invalid', 'movement_type': 'OTHER', 'date': 'not-a-date'},
        )
        self.assertEqual(product_response.status_code, 200)
        self.assertEqual(movement_response.status_code, 200)

    def test_main_pages_return_200(self):
        urls = [
            reverse('inventory:dashboard'),
            reverse('inventory:product_list'),
            reverse('inventory:category_list'),
            reverse('inventory:supplier_list'),
            reverse('inventory:movement_list'),
        ]
        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)

    def test_seed_inventory_creates_consistent_demo_data(self):
        output = StringIO()
        call_command('seed_inventory', stdout=output)

        self.assertEqual(Category.objects.count(), 5)
        self.assertEqual(Supplier.objects.count(), 5)
        self.assertEqual(Product.objects.count(), 16)
        self.assertEqual(StockMovement.objects.count(), 40)
        self.assertTrue(Product.objects.filter(current_stock__lte=F('minimum_stock')).exists())
        self.assertGreater(StockMovement.objects.dates('created_at', 'day').count(), 1)
        self.assertIn('40 movimientos', output.getvalue())
