# Inventory System

Aplicación web de inventario desarrollada con Django para gestionar productos, categorías, proveedores y movimientos de stock. Está diseñada como un ejercicio académico: prioriza un modelo de datos claro, reglas de negocio consistentes y una interfaz administrativa sencilla.

## Credenciales demo públicas

- Usuario: `demo`
- Contraseña: `demo12345`

Son credenciales intencionadamente públicas, exclusivas de esta demostración académica y no deben reutilizarse con datos reales.

## Funcionalidades

- Dashboard con métricas, últimos movimientos y alertas de stock mínimo.
- CRUD de productos, categorías y proveedores.
- Registro de entradas y salidas de stock.
- Búsqueda de productos y filtros por categoría, proveedor y estado de stock.
- Filtros de movimientos por producto, tipo y fecha.
- Protección de integridad: no se permiten existencias, precios ni cantidades negativas.
- Los movimientos son históricos e inmutables. Al eliminarlos se revierte su efecto sobre el stock, siempre que la operación sea válida.
- Área de lectura pública para revisión y acceso autenticado para crear, editar o eliminar registros.
- Administración de Django configurada y datos realistas de prueba.

## Tecnologías

- Python 3.13.
- Django 5.
- SQLite.
- Django Templates, HTML, CSS y Bootstrap 5.

## Modelo de datos

- `Category`: clasifica productos; el nombre es único.
- `Supplier`: almacena datos de proveedores; el nombre es único.
- `Product`: pertenece a una categoría y a un proveedor mediante claves foráneas protegidas (`PROTECT`). Tiene SKU único, precio, stock actual y stock mínimo.
- `StockMovement`: pertenece a un producto y representa una entrada (`IN`) o salida (`OUT`). Crear o eliminar un movimiento actualiza el stock de forma transaccional.

Las relaciones usan `related_name` (`products` y `movements`) y `PROTECT` para impedir eliminar categorías, proveedores o productos que tengan información relacionada. Hay restricciones de base de datos para los valores numéricos y para los tipos de movimiento válidos.

## Superusuario de demostración

Después de ejecutar las migraciones, crea el usuario de revisión antes de arrancar la aplicación. Este proyecto es una demostración académica sin datos reales y el usuario se eliminará al terminar la revisión.

```bash
export DJANGO_SUPERUSER_PASSWORD='demo12345'
python manage.py createsuperuser --username demo --email demo@example.com --noinput
unset DJANGO_SUPERUSER_PASSWORD
```

Con este usuario se puede iniciar sesión en `/login/` para crear, editar o eliminar registros, y en `/admin/` para acceder al panel de administración. No reutilices estas credenciales en un proyecto real ni con datos personales.

## Instalación local

```bash
git clone <URL_DEL_REPOSITORIO>
cd Proyecto_2
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py seed_inventory
export DJANGO_SUPERUSER_PASSWORD='demo12345'
python manage.py createsuperuser --username demo --email demo@example.com --noinput
unset DJANGO_SUPERUSER_PASSWORD
python manage.py runserver
```

Edita `.env` si necesitas otra clave o configuración. Para desarrollo local, los valores de `.env.example` son suficientes.

Abrir `http://127.0.0.1:8000/`. Si ese puerto está ocupado, usar por ejemplo `python manage.py runserver 8001` y abrir `http://127.0.0.1:8001/`.

## Acceso temporal desde otro equipo con Tailscale

Si Django se ejecuta en un equipo al que accedes por SSH, `127.0.0.1` apunta a ese equipo y no al navegador de tu ordenador. Para exponer la aplicación solo dentro de la red Tailscale, usa la IP de Tailscale del servidor:

```bash
source .venv/bin/activate
ALLOWED_HOSTS='127.0.0.1,localhost,IP_TAILSCALE_SERVIDOR' \
python manage.py runserver IP_TAILSCALE_SERVIDOR:8001
```

Por ejemplo, si la IP del servidor es `100.122.52.65`, abre desde otro dispositivo conectado a la misma red Tailscale:

```text
http://100.122.52.65:8001/
```

Este modo es solo para desarrollo y demostraciones privadas. Para la entrega pública se debe usar el despliegue WSGI de PythonAnywhere descrito más abajo.

## Acceso y revisión

La consulta de dashboard, productos, categorías, proveedores y movimientos es pública para que el profesor pueda revisar la aplicación sin credenciales.

Las acciones que modifican datos requieren iniciar sesión en `/login/`. Para la revisión académica usa el superusuario `demo` con contraseña `demo12345`, creado siguiendo la sección anterior. También permite acceder a `/admin/`.

Estas credenciales son deliberadamente públicas y exclusivas de esta demostración temporal. El usuario debe eliminarse o cambiarse antes de reutilizar el proyecto fuera de este ejercicio.

## Datos de prueba

```bash
python manage.py seed_inventory
```

El comando crea 5 categorías, 5 proveedores, 16 productos y 40 movimientos con marcas temporales separadas. Algunos productos quedan bajo su stock mínimo para comprobar las alertas.

Importante: el comando restablece los datos de inventario existentes (productos, categorías, proveedores y movimientos), pero no elimina usuarios de Django. Úsalo solo para iniciar o reiniciar una demostración.

## Tests y comprobaciones

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate
python manage.py test
python manage.py collectstatic --noinput
```

Los tests cubren creación de productos, stock bajo, entradas y salidas, bloqueo por stock insuficiente, inmutabilidad de movimientos, restricciones de base de datos, control de acceso a escrituras y respuesta HTTP de las páginas principales.

## Despliegue en PythonAnywhere

Estas instrucciones usan la configuración WSGI manual recomendada por PythonAnywhere. Consulta su [guía oficial de despliegue Django](https://help.pythonanywhere.com/pages/DeployExistingDjangoProject/) si tu cuenta muestra opciones distintas.

1. Sube el repositorio a GitHub y, desde una consola Bash de PythonAnywhere, clónalo:

```bash
git clone <URL_DEL_REPOSITORIO> ~/inventory_system
cd ~/inventory_system
python3.13 -m venv ~/.virtualenvs/inventory_system
source ~/.virtualenvs/inventory_system/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_inventory
export DJANGO_SUPERUSER_PASSWORD='demo12345'
python manage.py createsuperuser --username demo --email demo@example.com --noinput
unset DJANGO_SUPERUSER_PASSWORD
python manage.py collectstatic --noinput
```

2. En la pestaña **Web**, crea una aplicación con **Manual configuration**, selecciona la misma versión de Python y asigna el entorno virtual `~/.virtualenvs/inventory_system`.

3. Define `Source code` y `Working directory` como `/home/TU_USUARIO/inventory_system`. Después, sustituye el contenido del archivo WSGI que enlaza PythonAnywhere por este ejemplo, ajustando `TU_USUARIO` y la clave:

```python
import os
import sys

path = '/home/TU_USUARIO/inventory_system'
if path not in sys.path:
    sys.path.insert(0, path)

os.environ['DJANGO_SETTINGS_MODULE'] = 'inventory_system.settings'
os.environ['SECRET_KEY'] = 'PEGA_AQUI_UNA_CLAVE_LARGA_Y_ALEATORIA'
os.environ['DEBUG'] = 'False'
os.environ['ALLOWED_HOSTS'] = 'revertdev.pythonanywhere.com'
os.environ['CSRF_TRUSTED_ORIGINS'] = 'https://revertdev.pythonanywhere.com'

from django.core.wsgi import get_wsgi_application

application = get_wsgi_application()
```

Puedes generar una clave con:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

4. En **Static files** añade la asignación URL `/static/` hacia `/home/TU_USUARIO/inventory_system/staticfiles`, y pulsa **Reload**. En cada actualización posterior: `git pull`, `pip install -r requirements.txt` si cambian dependencias, `python manage.py migrate`, `python manage.py collectstatic --noinput` y **Reload**. La URL de producción prevista es `https://revertdev.pythonanywhere.com`.

La configuración de producción usa `DEBUG=False`, `ALLOWED_HOSTS`, cookies seguras, HTTPS y una clave secreta tomada de variables de entorno. Nunca subas la clave ni las credenciales al repositorio.

## Estructura

```text
.
├── inventory_system/       # Configuración global, URLs y WSGI
├── inventory/              # Modelos, formularios, vistas, admin, tests y seed
├── templates/              # Plantillas reutilizando base.html
├── manage.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Posibles mejoras

- Importación y exportación CSV con validación previa.
- Paginación para listados voluminosos.
- Gráficos de evolución de movimientos.
- Roles específicos para consulta y gestión si el sistema se amplía a varios operadores.
