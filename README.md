# PeakSport

Aplicación web para la gestión y visualización de productos deportivos, con una tienda para clientes y un panel para administradores.

## Funcionalidades

- **Clientes:** catálogo de productos, detalle de producto, reseñas y carrito de compras.
- **Cuentas:** registro e inicio de sesión, verificación en dos pasos con código por correo y recuperación de contraseña.
- **Administración:** crear, editar y eliminar productos, gestionar categorías y reseñas.

## Stack

Python · Flask · SQLAlchemy · PostgreSQL · SendGrid · HTML, CSS y JavaScript · Gunicorn

## Puesta en marcha

Requisitos: Python 3.12 y PostgreSQL.

```bash
git clone https://github.com/JhonatanVeri/PeakSport.git
cd PeakSport
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Copia `.env.example.txt` como `.env` y completa los valores. Luego crea las tablas e inicia la aplicación:

```bash
flask crear-tablas
flask run
```

## Variables de entorno

| Variable | Descripción |
|---|---|
| `POSTGRES_URI` | Cadena de conexión a PostgreSQL |
| `SECRET_KEY` | Clave para firmar las sesiones |
| `FLASK_ENV` | `development` o `production` |
| `MAIL_PASSWORD` | API key de SendGrid |
| `MAIL_DEFAULT_SENDER` | Remitente de los correos |

## Administrador

Registra una cuenta y cámbiale el rol:

```bash
python cambiar_rol_admin.py usuario@ejemplo.com
```

## Estructura

```
Administrador/   Panel de administración
Cliente/         Página principal, catálogo, producto y carrito
Apis/            API de productos, reseñas y recuperación de contraseña
login/           Registro e inicio de sesión
Seguridad/       Verificación en dos pasos
Modelo_de_Datos_PostgreSQL_y_CRUD/   Modelos y operaciones de base de datos
services/        Envío de correos
tests/           Pruebas de humo
```

## Pruebas

Con `POSTGRES_URI` apuntando a una base de datos de prueba:

```bash
python -m unittest discover -s tests -t . -v
```

GitHub Actions ejecuta estas pruebas en cada push y pull request.
