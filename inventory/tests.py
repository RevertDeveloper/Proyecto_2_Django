from django.core.exceptions import ValidationError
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

    def test_stock_out_with_insufficient_stock_is_blocked(self):
        with self.assertRaises(ValidationError):
            StockMovement.objects.create(
                product=self.product,
                movement_type=StockMovement.MovementType.OUT,
                quantity=99,
            )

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
