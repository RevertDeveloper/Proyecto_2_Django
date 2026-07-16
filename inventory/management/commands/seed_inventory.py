from datetime import datetime, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from inventory.models import Category, Product, StockMovement, Supplier


class Command(BaseCommand):
    help = 'Crea datos de prueba realistas para el sistema de inventario.'

    @transaction.atomic
    def handle(self, *args, **options):
        StockMovement.objects.all().delete()
        Product.objects.all().delete()
        Category.objects.all().delete()
        Supplier.objects.all().delete()

        base_time = timezone.make_aware(datetime(2026, 1, 5, 9, 2))

        categories = {
            name: Category.objects.create(name=name, description=description)
            for name, description in [
                ('Electrónica', 'Dispositivos y accesorios tecnológicos.'),
                ('Oficina', 'Material habitual para espacios administrativos.'),
                ('Limpieza', 'Productos para higiene y mantenimiento.'),
                ('Herramientas', 'Herramientas manuales de uso general.'),
                ('Consumibles', 'Artículos de reposición frecuente.'),
            ]
        }

        suppliers = {
            name: Supplier.objects.create(
                name=name,
                contact_name=contact,
                email=email,
                phone=phone,
                address=address,
            )
            for name, contact, email, phone, address in [
                ('Suministros Norte', 'Laura Méndez', 'compras@suministrosnorte.es', '944 120 330', 'Bilbao'),
                ('Global Office', 'Carlos Prieto', 'ventas@globaloffice.es', '911 220 480', 'Madrid'),
                ('TecnoMarket', 'Nerea Santos', 'pedidos@tecnomarket.es', '932 450 118', 'Barcelona'),
                ('Limpiezas Pro', 'Marcos Rivas', 'clientes@limpiezaspro.es', '963 778 221', 'Valencia'),
                ('Industrial Base', 'Ana Robles', 'industrial@base.es', '955 610 902', 'Sevilla'),
            ]
        }

        product_rows = [
            ('Teclado inalámbrico', 'TEC-001', 'Teclado compacto con receptor USB.', 'Electrónica', 'TecnoMarket', '29.90', 5),
            ('Ratón óptico', 'TEC-002', 'Ratón ergonómico para oficina.', 'Electrónica', 'TecnoMarket', '12.50', 8),
            ('Monitor 24 pulgadas', 'TEC-003', 'Monitor LED Full HD.', 'Electrónica', 'TecnoMarket', '139.00', 3),
            ('Cable HDMI', 'TEC-004', 'Cable HDMI 2 metros.', 'Electrónica', 'Suministros Norte', '7.95', 10),
            ('Memoria USB 64GB', 'TEC-005', 'Unidad USB 3.0.', 'Electrónica', 'TecnoMarket', '9.95', 12),
            ('Papel A4', 'OFI-001', 'Paquete de 500 hojas.', 'Oficina', 'Global Office', '4.80', 20),
            ('Tóner negro', 'OFI-002', 'Cartucho compatible para impresora láser.', 'Consumibles', 'Global Office', '46.00', 4),
            ('Archivador azul', 'OFI-003', 'Archivador de palanca tamaño A4.', 'Oficina', 'Global Office', '3.20', 15),
            ('Bolígrafos gel', 'OFI-004', 'Caja de 12 bolígrafos negros.', 'Consumibles', 'Suministros Norte', '6.40', 10),
            ('Guantes de nitrilo', 'LIM-001', 'Caja de 100 unidades.', 'Limpieza', 'Limpiezas Pro', '8.90', 12),
            ('Alcohol de limpieza', 'LIM-002', 'Garrafa de 5 litros.', 'Limpieza', 'Limpiezas Pro', '14.30', 6),
            ('Bayetas microfibra', 'LIM-003', 'Pack de 10 bayetas.', 'Limpieza', 'Limpiezas Pro', '5.75', 8),
            ('Destornillador plano', 'HER-001', 'Destornillador mango antideslizante.', 'Herramientas', 'Industrial Base', '4.60', 6),
            ('Taladro compacto', 'HER-002', 'Taladro eléctrico 500W.', 'Herramientas', 'Industrial Base', '58.00', 2),
            ('Cinta aislante', 'HER-003', 'Rollo negro 20 metros.', 'Consumibles', 'Industrial Base', '2.10', 10),
            ('Regleta 6 tomas', 'TEC-006', 'Regleta con interruptor.', 'Electrónica', 'Suministros Norte', '11.90', 5),
        ]

        for index, row in enumerate(product_rows):
            name, sku, description, category, supplier, price, minimum_stock = row
            product = Product.objects.create(
                name=name,
                sku=sku,
                description=description,
                category=categories[category],
                supplier=suppliers[supplier],
                unit_price=Decimal(price),
                current_stock=0,
                minimum_stock=minimum_stock,
                is_active=True,
            )
            created_at = base_time + timedelta(days=index // 6, hours=index % 6, minutes=4 * index)
            Product.objects.filter(pk=product.pk).update(created_at=created_at, updated_at=created_at)

        product_by_sku = {product.sku: product for product in Product.objects.all()}
        movement_plan = [
            ('TEC-001', 'IN', 18), ('TEC-002', 'IN', 25), ('TEC-003', 'IN', 7), ('TEC-004', 'IN', 35),
            ('TEC-005', 'IN', 30), ('OFI-001', 'IN', 80), ('OFI-002', 'IN', 12), ('OFI-003', 'IN', 40),
            ('OFI-004', 'IN', 35), ('LIM-001', 'IN', 25), ('LIM-002', 'IN', 14), ('LIM-003', 'IN', 22),
            ('HER-001', 'IN', 18), ('HER-002', 'IN', 5), ('HER-003', 'IN', 28), ('TEC-006', 'IN', 12),
            ('TEC-001', 'OUT', 14), ('TEC-002', 'OUT', 10), ('TEC-003', 'OUT', 5), ('TEC-004', 'OUT', 12),
            ('TEC-005', 'OUT', 20), ('OFI-001', 'OUT', 55), ('OFI-002', 'OUT', 9), ('OFI-003', 'OUT', 18),
            ('OFI-004', 'OUT', 21), ('LIM-001', 'OUT', 16), ('LIM-002', 'OUT', 9), ('LIM-003', 'OUT', 10),
            ('HER-001', 'OUT', 9), ('HER-002', 'OUT', 3), ('HER-003', 'OUT', 17), ('TEC-006', 'OUT', 8),
            ('OFI-001', 'IN', 12), ('TEC-004', 'OUT', 9), ('LIM-002', 'IN', 3), ('OFI-002', 'OUT', 1),
            ('TEC-001', 'IN', 1), ('HER-002', 'IN', 1), ('TEC-006', 'OUT', 1), ('LIM-001', 'OUT', 2),
        ]

        for index, (sku, movement_type, quantity) in enumerate(movement_plan):
            movement = StockMovement.objects.create(
                product=product_by_sku[sku],
                movement_type=movement_type,
                quantity=quantity,
                notes='Carga inicial' if index < len(product_rows) else 'Ajuste por operación diaria',
            )
            created_at = base_time + timedelta(
                days=index // 8,
                hours=(index * 3) % 9,
                minutes=15 + ((index * 17) % 45),
            )
            StockMovement.objects.filter(pk=movement.pk).update(created_at=created_at)

        self.stdout.write(
            self.style.SUCCESS(
                'Datos de inventario creados correctamente: '
                f'{len(categories)} categorías, {len(suppliers)} proveedores, '
                f'{len(product_rows)} productos y {len(movement_plan)} movimientos.'
            )
        )
