# Inventory System

Aplicación web de inventario construida con Django. Permite gestionar productos, categorías, proveedores y movimientos de entrada o salida de stock desde una interfaz limpia y sencilla.

## Funcionalidades principales

- Dashboard con métricas generales, últimos movimientos y alertas de stock mínimo.
- CRUD completo de productos, categorías y proveedores.
- Registro de entradas y salidas de stock.
- Validación para impedir salidas que dejen el stock en negativo.
- Filtros de productos por categoría, proveedor, búsqueda y estado de stock.
- Filtros de movimientos por producto, tipo y fecha.
- Badges visuales para stock bajo, stock correcto, entradas, salidas y estado activo.
- Django Admin configurado para todos los modelos.
- Comando de carga de datos realistas para pruebas.
- Tests básicos de modelos, movimientos y páginas principales.

## Tecnologías usadas

- Python 3.11 o superior.
- Django 5.
- SQLite.
- Django Templates.
- HTML, CSS y Bootstrap 5.

## Modelos principales

- `Category`: categorías únicas para clasificar productos.
- `Supplier`: proveedores únicos con datos de contacto.
- `Product`: producto con SKU único, precio, stock actual, stock mínimo y estado.
- `StockMovement`: registro histórico de entradas y salidas. Al crear un movimiento se actualiza el stock del producto.

## Instalación

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py seed_inventory
python manage.py createsuperuser
python manage.py runserver
```

Abrir en el navegador:

```text
http://127.0.0.1:8000/
```

Panel de administración:

```text
http://127.0.0.1:8000/admin/
```

## Datos de prueba

```bash
python manage.py seed_inventory
```

No se crea un superusuario automáticamente. Para probar el admin, usa:

```bash
python manage.py createsuperuser
```

## Tests

```bash
python manage.py test
```

Los tests cubren creación de productos, detección de stock bajo, entradas, salidas, bloqueo por stock insuficiente y respuesta HTTP 200 de las páginas principales.

## Estructura del proyecto

```text
.
├── manage.py
├── requirements.txt
├── README.md
├── .gitignore
├── inventory_system/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── inventory/
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   ├── views.py
│   ├── management/
│   │   └── commands/
│   │       └── seed_inventory.py
│   └── migrations/
└── templates/
    ├── base.html
    └── inventory/
        ├── dashboard.html
        ├── product_list.html
        ├── product_detail.html
        ├── product_form.html
        ├── product_confirm_delete.html
        ├── category_list.html
        ├── category_form.html
        ├── category_confirm_delete.html
        ├── supplier_list.html
        ├── supplier_form.html
        ├── supplier_confirm_delete.html
        ├── movement_list.html
        ├── movement_form.html
        └── movement_confirm_delete.html
```

