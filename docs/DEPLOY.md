# Desplegar PeakSport

Aplicación en Render, base de datos en Neon y correo con Brevo, todo en planes gratuitos.
Las claves se pegan en el panel de cada servicio; nunca se guardan en el repositorio.

## 1. Base de datos (Neon)

1. Crea un proyecto en la región **AWS US East (Ohio)**.
2. Copia la cadena de conexión. Debe empezar por `postgresql://`.

## 2. Correo (Brevo)

El código para iniciar sesión llega por correo, así que sin este paso nadie puede entrar.

1. Crea la cuenta y verifica el remitente (*Senders*).
2. En *SMTP & API* genera una clave SMTP. Apunta el usuario SMTP que muestra esa pantalla.

Render gratuito [bloquea los puertos 25, 465 y 587](https://render.com/changelog/free-web-services-will-no-longer-allow-outbound-traffic-to-smtp-ports);
por eso se usa el 2525. Render no documenta ese puerto: si el correo no sale, revisa los
registros del servicio y considera un plan de pago.

## 3. Aplicación (Render)

1. *New > Blueprint* y elige este repositorio; Render lee `render.yaml`.
2. Completa las variables:

| Variable | Valor |
|---|---|
| `POSTGRES_URI` | La cadena de Neon |
| `PUBLIC_BASE_URL` | La dirección del servicio, `https://....onrender.com`, sin `/` final |
| `ADMIN_EMAIL` | Un correo tuyo que puedas leer |
| `ADMIN_PASSWORD` | Contraseña larga y única |
| `MAIL_USERNAME` | Usuario SMTP de Brevo |
| `MAIL_PASSWORD` | Clave SMTP de Brevo |
| `MAIL_DEFAULT_SENDER` | El remitente verificado |

Al arrancar se crean las tablas, unos productos de ejemplo (si no hay ninguno) y el
administrador. Si Render asigna otra dirección, corrige `PUBLIC_BASE_URL`.

## 4. Comprobar

- `/health` responde `healthy`.
- Inicias sesión con el administrador y llega el código.
- Guardas un cambio en el panel sin error 403 (si aparece, revisa `PUBLIC_BASE_URL`).

## Limitaciones

- **Las imágenes subidas desde el panel se pierden** en cada despliegue o reinicio: el disco
  es temporal. Las que están en el repositorio sí se conservan.
- El servicio se duerme sin visitas; la primera carga tarda cerca de un minuto.
- El límite de intentos usa la IP del cliente. Comprueba en los registros que no sea la
  misma para todos; si lo es, ajusta `PROXIES`.
