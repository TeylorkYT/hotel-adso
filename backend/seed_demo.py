"""Datos de demostración para la revisión del proyecto.

Crea/actualiza usuarios de prueba, configuración del sitio, galería y
verifica que existan las habitaciones de ejemplo.

Es idempotente: se puede ejecutar varias veces sin duplicar registros.

Uso (desde la carpeta backend, con el entorno virtual activo):
    python seed_demo.py
"""

import shutil
from pathlib import Path

from core.security import hash_password
from db.database import SessionLocal, engine
from models.config_models import SiteConfig
from models.gallery_model import GalleryImage
from models.room_model import Room
from models.user_model import User

BASE_DIR = Path(__file__).resolve().parent
ROOMS_DIR = BASE_DIR / "static" / "images" / "rooms"
GALLERY_DIR = BASE_DIR / "static" / "images" / "gallery"
MAP_URL = (
    "https://www.google.com/maps/embed?origin=mfe"
    "&pb=!1m3!2m1!1sPuerto+As%C3%ADs,+Putumayo,+Colombia!6i14"
)

USERS = [
    {
        "email": "admin@hotel.com",
        "password": "Admin123!",
        "names": "Administrador",
        "surnames": "ADSO",
        "document_type": "CC",
        "document_number": "1000000001",
        "role": "Admin",
        "disabled": False,
    },
    {
        "email": "recepcion@hotel.com",
        "password": "Recepcion123!",
        "names": "Laura",
        "surnames": "Recepción",
        "document_type": "CC",
        "document_number": "1000000002",
        "role": "receptionist",
        "disabled": False,
    },
    {
        "email": "cliente@hotel.com",
        "password": "Cliente123!",
        "names": "Carlos",
        "surnames": "Huésped",
        "document_type": "CC",
        "document_number": "1000000003",
        "role": "guest",
        "disabled": False,
    },
    {
        "email": "inactivo@hotel.com",
        "password": "Inactivo123!",
        "names": "Sofía",
        "surnames": "Inactiva",
        "document_type": "CC",
        "document_number": "1000000004",
        "role": "guest",
        "disabled": True,
    },
]

ROOMS = [
    {
        "room_number": "101",
        "type": "estandar",
        "description": "Habitación con cama doble, baño privado y vista al jardín.",
        "price_per_night": 180000,
        "capacity": 2,
        "amenities": ["WiFi", "TV", "Aire acondicionado", "Baño privado"],
        "status": "disponible",
        "images": ["/static/images/rooms/101.jpg"],
    },
    {
        "room_number": "102",
        "type": "doble",
        "description": "Amplia habitación con dos camas y espacio de trabajo.",
        "price_per_night": 260000,
        "capacity": 4,
        "amenities": ["WiFi", "TV", "Escritorio", "Frigobar"],
        "status": "disponible",
        "images": ["/static/images/rooms/102.jpg"],
    },
    {
        "room_number": "201",
        "type": "suite",
        "description": "Suite con sala de estar y vista panorámica.",
        "price_per_night": 420000,
        "capacity": 3,
        "amenities": ["WiFi", "TV", "Jacuzzi", "Sala de estar", "Minibar"],
        "status": "disponible",
        "images": ["/static/images/rooms/201.jpg"],
    },
    {
        "room_number": "202",
        "type": "familiar",
        "description": "Ideal para familias, con camas múltiples y zona de juegos.",
        "price_per_night": 520000,
        "capacity": 6,
        "amenities": ["WiFi", "TV", "Cocina", "Zona de juegos"],
        "status": "disponible",
        "images": ["/static/images/rooms/202.jpg"],
    },
    {
        "room_number": "301",
        "type": "suite presidencial",
        "description": "Nuestra suite más exclusiva, con terraza privada y servicio personalizado.",
        "price_per_night": 780000,
        "capacity": 4,
        "amenities": ["WiFi", "TV", "Jacuzzi", "Terraza privada", "Servicio a la habitación"],
        "status": "disponible",
        "images": ["/static/images/rooms/301.jpg"],
    },
]


def seed_users(db):
    for data in USERS:
        user = db.query(User).filter(User.email == data["email"]).first()
        if not user:
            user = User(email=data["email"], password=hash_password(data["password"]))
            db.add(user)
        user.names = data["names"]
        user.surnames = data["surnames"]
        user.document_type = data["document_type"]
        user.document_number = data["document_number"]
        user.role = data["role"]
        user.disabled = data["disabled"]
        user.password = hash_password(data["password"])
    db.commit()


def seed_rooms(db):
    for data in ROOMS:
        room = db.query(Room).filter(Room.room_number == data["room_number"]).first()
        if not room:
            room = Room(room_number=data["room_number"])
            db.add(room)
        for field, value in data.items():
            setattr(room, field, value)
        room.created_by = "seed@hotel.com"
        room.updated_by = "seed@hotel.com"
    db.commit()


def seed_config(db):
    config = db.query(SiteConfig).first()
    if not config:
        config = SiteConfig()
        db.add(config)
    config.hotel_name = "ADSO Hotel"
    config.nit = "000000000-0"
    config.address = "Puerto Asís, Putumayo, Colombia"
    config.phone = "+57 300 000 0000"
    config.email = "recepcion@hotel.com"
    config.logo_url = "/static/images/logo.jpeg"
    config.google_maps_embed = MAP_URL
    config.check_in_time = "15:00"
    config.check_out_time = "11:00"
    config.facebook_url = "https://facebook.com"
    config.instagram_url = "https://instagram.com"
    config.social_networks = [
        {"name": "Facebook", "url": "https://facebook.com", "icon": "fa-brands fa-facebook-f"},
        {"name": "Instagram", "url": "https://instagram.com", "icon": "fa-brands fa-instagram"},
        {"name": "WhatsApp", "url": "https://wa.me/573000000000", "icon": "fa-brands fa-whatsapp"},
    ]
    config.menu = [
        {"title": "Inicio", "path": "/"},
        {"title": "Habitaciones", "path": "/rooms"},
        {"title": "Galería", "path": "/gallery"},
    ]
    db.commit()


def seed_gallery(db):
    GALLERY_DIR.mkdir(parents=True, exist_ok=True)
    titles = {
        "101": "Habitación 101 — Estándar",
        "102": "Habitación 102 — Doble",
        "201": "Habitación 201 — Suite",
        "202": "Habitación 202 — Familiar",
        "301": "Habitación 301 — Suite Presidencial",
    }
    for number, title in titles.items():
        source = ROOMS_DIR / f"{number}.jpg"
        if not source.exists():
            print(f"  ⚠ Falta la imagen {source}")
            continue
        target_name = f"galeria-{number}.jpg"
        target = GALLERY_DIR / target_name
        if not target.exists():
            shutil.copyfile(source, target)

        url = f"/static/images/gallery/{target_name}"
        if not db.query(GalleryImage).filter(GalleryImage.url == url).first():
            db.add(
                GalleryImage(
                    url=url,
                    title=title,
                    uploaded_by="admin@hotel.com",
                )
            )
    db.commit()


def main():
    print(f"Base de datos en uso: {engine.url.get_backend_name()} ({engine.url.database})")
    db = SessionLocal()
    try:
        seed_users(db)
        seed_rooms(db)
        seed_config(db)
        seed_gallery(db)

        print("\nUsuarios de prueba:")
        for data in USERS:
            print(f"  {data['email']:24} {data['password']:15} rol: {data['role']}")
        print(f"\nHabitaciones: {db.query(Room).count()}")
        print(f"Imágenes de galería: {db.query(GalleryImage).count()}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
