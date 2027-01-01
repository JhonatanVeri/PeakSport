# PeakSport

Aplicación web para la gestión y visualización de productos deportivos, con una tienda para clientes y un panel para administradores.

## Inicio rápido con Docker

```bash
docker compose up --build -d
```

La tienda queda en <http://localhost:5050>, con la base de datos creada y algunos productos de ejemplo.

Para tener un administrador, define `ADMIN_EMAIL` y `ADMIN_PASSWORD` antes de levantar (por ejemplo en un archivo `.env`, que no se sube).

- El código de verificación del inicio de sesión aparece en `docker compose logs web`.
- Para enviarlo por correo, define `MFA_CODIGO_EN_CONSOLA=0` y `MAIL_PASSWORD` con tu clave de SendGrid.
- Para empezar de cero: `docker compose down -v`.

## Funcionalidades

- **Clientes:** catálogo de productos, detalle de producto, reseñas y carrito de compras.
- **Cuentas:** registro e inicio de sesión, verificación en dos pasos con código por correo y recuperación de contraseña.
- **Administración:** crear, editar y eliminar productos, gestionar categorías y reseñas.

## Stack

Python · Flask · SQLAlchemy · PostgreSQL · SendGrid · HTML, CSS y JavaScript · Gunicorn

## Arquitectura de alto nivel

```mermaid
flowchart LR
    U["Cliente o administrador"] --> APP["Flask + Gunicorn<br/>plantillas y API"]
    APP --> DB[("PostgreSQL")]
    APP --> FS[("Archivos locales<br/>sesiones e imágenes")]
    APP -->|"códigos y recuperación"| SG["SendGrid"]
```

## Modelo entidad-relación

```mermaid
erDiagram
    cart_items {
        bigint id PK
        bigint cart_id FK
        bigint producto_id FK
        integer cantidad
        bigint precio_unitario
        datetime created_at
        datetime updated_at
    }
    carts {
        bigint id PK
        bigint usuario_id FK
        varchar session_id
        boolean activo
        datetime created_at
        datetime updated_at
    }
    categorias {
        bigint id PK
        varchar nombre
        varchar slug
        text descripcion
        bigint padre_id FK
        datetime created_at
    }
    password_reset_tokens {
        bigint id PK
        bigint usuario_id FK
        varchar token_hash
        datetime expires_at
        boolean used
        datetime used_at
        datetime created_at
        varchar ip_address
    }
    producto_categorias {
        bigint producto_id PK, FK
        bigint categoria_id PK, FK
    }
    producto_imagenes {
        bigint id PK
        bigint producto_id FK
        text url
        text alt
        integer orden
        boolean es_portada
        datetime created_at
    }
    productos {
        bigint id PK
        varchar nombre
        varchar slug
        text descripcion
        bigint precio_centavos
        varchar moneda
        integer stock
        varchar sku
        boolean activo
        bigint usuario_id FK
        datetime created_at
        datetime updated_at
    }
    resenas {
        bigint id PK
        bigint producto_id FK
        bigint usuario_id FK
        integer calificacion
        text comentario
        boolean compra_verificada
        boolean visible
        varchar estado
        text motivo_moderacion
        integer num_reportes
        bigint moderado_por FK
        datetime moderado_at
        datetime created_at
        datetime updated_at
    }
    usuarios {
        bigint id PK
        varchar correo
        varchar contrasena
        varchar nombre_completo
        date fecha_nacimiento
        boolean verificacion
        varchar rol
        datetime created_at
        datetime updated_at
    }
    carts ||--o{ cart_items : "cart_id"
    categorias |o--o{ categorias : "padre_id"
    categorias ||--o{ producto_categorias : "categoria_id"
    productos ||--o{ cart_items : "producto_id"
    productos ||--o{ producto_categorias : "producto_id"
    productos ||--o{ producto_imagenes : "producto_id"
    productos ||--o{ resenas : "producto_id"
    usuarios |o--o{ carts : "usuario_id"
    usuarios |o--o{ productos : "usuario_id"
    usuarios |o--o{ resenas : "moderado_por"
    usuarios ||--o{ password_reset_tokens : "usuario_id"
    usuarios ||--o{ resenas : "usuario_id"
```

## Puesta en marcha

Requisitos: Python 3.12 y PostgreSQL.

```bash
git clone https://github.com/JhonatanVeri/PeakSport.git
cd PeakSport
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Copia `.env.example` como `.env` y completa los valores. Luego crea las tablas e inicia la aplicación:

```bash
flask crear-tablas
flask run
```

## Variables de entorno

| Variable | Descripción |
|---|---|
| `POSTGRES_URI` | Cadena de conexión a PostgreSQL |
| `SECRET_KEY` | Clave para firmar las sesiones; obligatoria, igual que `POSTGRES_URI` |
| `SESSION_COOKIE_SECURE` | `1` en producción; `0` para probar en local por HTTP |
| `PROXIES` | Número de proxies delante de la aplicación; sin esto, detrás de uno los límites por IP son compartidos |
| `IVA_PORCENTAJE` | `0` si los precios ya incluyen IVA |
| `PUBLIC_BASE_URL` | Dirección pública del sitio (por ejemplo `https://tienda.ejemplo.com`); sin ella no se envían correos para restablecer la contraseña |
| `FLASK_ENV` | `development` o `production` (por defecto) |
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

## Colaboradores

- Jhonatan Felipe Vera Rico ([@JhonatanVeri](https://github.com/JhonatanVeri))
- Luis Jherson Sanchez Florez ([@jhersonsanchez905-art](https://github.com/jhersonsanchez905-art))
- Sebastian Valero ([@Sebxxs12](https://github.com/Sebxxs12))

## Base de datos e imágenes

- **Migraciones:** `flask --app app db upgrade` crea o actualiza el esquema. En una base creada antes de
  las migraciones, márcala una vez con `flask --app app db stamp head`.
- **Fotos:** con `CLOUDINARY_URL` se guardan en Cloudinary; sin ella, en `static/uploads`.
