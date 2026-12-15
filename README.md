# Hotel ADSO

Aplicación web para la gestión de un hotel: sitio público con carrusel de
habitaciones, autenticación de usuarios y panel administrativo para gestionar
habitaciones y la configuración del sitio.

- **Backend:** FastAPI + SQLAlchemy + PostgreSQL.
- **Frontend:** Vue 3 + Vite + Tailwind CSS 4 + SweetAlert2.

## Acceso en línea (AWS)

El proyecto se encuentra desplegado en una instancia EC2 de AWS (Ubuntu + PostgreSQL + Nginx) y es accesible públicamente desde cualquier dispositivo en:

- **URL:** `http://77.113.247.9` *(usar `http://`, sin `https://`)*


## Estructura

```
proyecto/
├── backend/          API FastAPI, conexión PostgreSQL e imágenes
│   ├── db/           Configuración de conexión y sesión SQLAlchemy
│   └── static/       Logo e imágenes de habitaciones y galería
└── frontend/         Aplicación Vue
```

## Requisitos

- Python 3.11 o superior
- Node.js 22 o superior (incluye npm)
- PostgreSQL (base de datos `dbhotel`)

## 1. Ejecutar el backend

```bash
cd backend
python -m venv .venv

# Linux / macOS
source .venv/bin/activate

# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt
uvicorn main:app --reload
```

Queda disponible en `http://127.0.0.1:8000`.

> Copia `backend/.env.example` como `backend/.env` y configura `DATABASE_URL`
> apuntando a tu base de datos PostgreSQL (por ejemplo `dbhotel`) usando el
> prefijo `postgresql+psycopg://...` (driver `psycopg` v3), junto con `SECRET_KEY`.

## 2. Ejecutar el frontend

En otra terminal:

```bash
cd frontend
npm install
npm run dev
```

Abre **`http://localhost:5173`**.

> El archivo `frontend/.env` ya viene configurado con
> `VITE_BACKEND_URL=http://127.0.0.1:8000`.

## Usuarios de prueba

| Rol | Correo | Contraseña |
|---|---|---|
| Administrador | `admin@hotel.com` | `Admin123!` |
| Recepción | `recepcion@hotel.com` | `Recepcion123!` |
| Huésped | `cliente@hotel.com` | `Cliente123!` |
| Inactivo (para probar el bloqueo) | `inactivo@hotel.com` | `Inactivo123!` |

Al iniciar sesión como administrador se abre directamente
`/admin/dashboard`. El usuario con rol huésped vuelve al inicio.

## Datos incluidos

- 5 habitaciones (101, 102, 201, 202 y 301) con precio, capacidad, amenidades
  y fotografías en `backend/static/images/rooms/`.
- Galería de ejemplo en `backend/static/images/gallery/`.
- Configuración del sitio: nombre, contacto, horarios, menú, redes sociales y
  mapa de Google embebido.

## Alcance actual

Implementado:

- Inicio público con carrusel automático, tarjetas de habitaciones y descuentos
  de temporada.
- Vistas públicas de catálogo de Habitaciones (`/rooms` con filtros y paginación)
  y Detalle de habitación (`/rooms/:room_id`).
- Registro, inicio de sesión y recuperación de contraseña (OAuth2 / JWT).
- Panel administrativo: Dashboard, CRUD de habitaciones y configuración del
  sitio (incluye mapa, logo, menú y redes).
- API REST del proyecto.

Pendiente (se muestra como "Módulo en construcción" en el panel admin):

- Administración de Galería, Usuarios y Reservas.

## Notas

- La recuperación de contraseña no envía correos: el enlace se imprime en la
  consola del backend.
- El CORS del backend está configurado para `localhost` y `127.0.0.1` en los
  puertos 5173 y 5174.
