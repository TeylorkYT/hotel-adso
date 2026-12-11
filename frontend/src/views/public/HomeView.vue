<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue';
import { fetchRooms } from '../../services/roomService';

const backendUrl = import.meta.env.VITE_BACKEND_URL || 'http://127.0.0.1:8000';

const AUTOPLAY_MS = 6000;
const prefersReducedMotion =
    typeof window !== 'undefined' &&
    window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;

const rooms = ref([]);
const isLoading = ref(true);
const hasError = ref(false);
const activeIndex = ref(0);
const isPaused = ref(false);
const imageErrors = ref({});

let timer = null;
let touchStartX = 0;

const typeLabels = {
    estandar: 'Estándar',
    doble: 'Doble',
    suite: 'Suite',
    familiar: 'Familiar',
    cabaña: 'Cabaña',
    'suite presidencial': 'Suite Presidencial',
};

const formatType = (type) => {
    const key = String(type || '').trim().toLowerCase();
    return typeLabels[key] || type || 'Habitación';
};

const capacityLabel = (capacity) => {
    const value = Number(capacity) || 0;
    return `${value} ${value === 1 ? 'persona' : 'personas'}`;
};

const formatCurrency = (value) => {
    return new Intl.NumberFormat('es-CO', {
        style: 'currency',
        currency: 'COP',
        maximumFractionDigits: 0,
    }).format(Number(value || 0));
};

const getImageUrl = (path) => {
    if (!path) return '';
    if (path.startsWith('http')) return path;
    const base = backendUrl.replace(/\/+$/, '');
    return `${base}${path.startsWith('/') ? path : `/${path}`}`;
};

// Descuentos de temporada por número de habitación (editable).
// Para quitar uno, borra su línea; para agregar otro, usa el número como clave.
const seasonalOffers = {
    '102': { discount: 15, label: 'Temporada baja' },
    '301': { discount: 20, label: 'Temporada baja' },
};

const getOffer = (room) => seasonalOffers[String(room.room_number)] || null;

const finalPrice = (room) => {
    const price = Number(room.price_per_night) || 0;
    const offer = getOffer(room);
    if (!offer) return price;
    return Math.round((price * (1 - offer.discount / 100)) / 1000) * 1000;
};

const savings = (room) => Math.max(0, Number(room.price_per_night || 0) - finalPrice(room));

// Habitaciones disponibles; si ninguna está marcada como tal, se usan todas.
const availableRooms = computed(() => {
    const disponibles = rooms.value.filter((room) => room.status === 'disponible');
    return disponibles.length ? disponibles : rooms.value;
});

// Una diapositiva por habitación disponible (usa su primera imagen como portada).
const slides = computed(() => {
    const conImagen = availableRooms.value.filter(
        (room) => Array.isArray(room.images) && room.images.length > 0
    );
    return conImagen.length ? conImagen : availableRooms.value;
});

const activeRoom = computed(() => slides.value[activeIndex.value] || null);

const stopAutoplay = () => {
    if (timer) {
        clearInterval(timer);
        timer = null;
    }
};

const startAutoplay = () => {
    stopAutoplay();
    if (prefersReducedMotion || isPaused.value || slides.value.length <= 1) return;
    timer = setInterval(() => {
        if (!document.hidden) {
            activeIndex.value = (activeIndex.value + 1) % slides.value.length;
        }
    }, AUTOPLAY_MS);
};

const goTo = (index) => {
    const total = slides.value.length;
    if (!total) return;
    activeIndex.value = ((index % total) + total) % total;
    startAutoplay();
};

const next = () => goTo(activeIndex.value + 1);
const prev = () => goTo(activeIndex.value - 1);

const pause = () => {
    isPaused.value = true;
    stopAutoplay();
};

const resume = () => {
    isPaused.value = false;
    startAutoplay();
};

const loadRooms = async () => {
    isLoading.value = true;
    hasError.value = false;
    try {
        const data = await fetchRooms({ limit: 100 });
        rooms.value = Array.isArray(data) ? data : [];
        activeIndex.value = 0;
        imageErrors.value = {};
        startAutoplay();
    } catch (error) {
        hasError.value = true;
        rooms.value = [];
        console.error('Error al cargar las habitaciones del Home:', error);
    } finally {
        isLoading.value = false;
    }
};

const onTouchStart = (event) => {
    touchStartX = event.changedTouches?.[0]?.clientX ?? 0;
};

const onTouchEnd = (event) => {
    const delta = (event.changedTouches?.[0]?.clientX ?? 0) - touchStartX;
    if (Math.abs(delta) < 50) return;
    delta < 0 ? next() : prev();
};

const handleVisibilityChange = () => {
    if (document.hidden) {
        stopAutoplay();
    } else if (!isPaused.value) {
        startAutoplay();
    }
};

onMounted(async () => {
    document.addEventListener('visibilitychange', handleVisibilityChange);
    await loadRooms();
});

onBeforeUnmount(() => {
    stopAutoplay();
    document.removeEventListener('visibilitychange', handleVisibilityChange);
});
</script>

<template>
    <section
        class="relative h-[72vh] min-h-[520px] w-full overflow-hidden bg-slate-900 focus:outline-none"
        role="region"
        aria-roledescription="carrusel"
        aria-label="Habitaciones destacadas"
        tabindex="0"
        @mouseenter="pause"
        @mouseleave="resume"
        @focusin="pause"
        @focusout="resume"
        @keydown.left.prevent="prev"
        @keydown.right.prevent="next"
        @touchstart.passive="onTouchStart"
        @touchend.passive="onTouchEnd"
    >
        <!-- Cargando -->
        <div
            v-if="isLoading"
            class="absolute inset-0 z-10 flex flex-col items-center justify-center gap-3 bg-slate-900 text-slate-300"
        >
            <i class="fa-solid fa-circle-notch fa-spin text-4xl text-sky-500"></i>
            <p class="text-sm font-medium">Cargando habitaciones destacadas...</p>
        </div>

        <!-- Error -->
        <div
            v-else-if="hasError"
            class="absolute inset-0 z-10 flex flex-col items-center justify-center gap-3 bg-slate-900 px-6 text-center text-slate-300"
        >
            <i class="fa-solid fa-triangle-exclamation text-4xl text-amber-400"></i>
            <p class="text-base font-semibold text-white">No pudimos cargar las habitaciones</p>
            <p class="max-w-md text-sm text-slate-400">
                Revisa que el servidor esté en ejecución e inténtalo de nuevo.
            </p>
            <button
                type="button"
                @click="loadRooms"
                class="mt-2 inline-flex items-center gap-2 rounded-lg bg-sky-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-sky-500 transition-colors"
            >
                <i class="fa-solid fa-rotate-right"></i>
                <span>Reintentar</span>
            </button>
        </div>

        <!-- Sin habitaciones -->
        <div
            v-else-if="slides.length === 0"
            class="absolute inset-0 z-10 flex flex-col items-center justify-center gap-3 bg-slate-900 px-6 text-center text-slate-300"
        >
            <i class="fa-solid fa-bed text-5xl text-slate-600"></i>
            <p class="text-base font-semibold text-white">Aún no hay habitaciones destacadas</p>
            <p class="max-w-md text-sm text-slate-400">
                Cuando registres habitaciones en el panel de administración, aparecerán aquí.
            </p>
            <RouterLink
                to="/rooms"
                class="mt-2 inline-flex items-center gap-2 rounded-lg border border-white/30 px-4 py-2.5 text-sm font-semibold text-white hover:bg-white/10 transition-colors"
            >
                <span>Ver habitaciones</span>
                <i class="fa-solid fa-arrow-right text-xs"></i>
            </RouterLink>
        </div>

        <!-- Diapositivas -->
        <template v-else>
            <div
                v-for="(room, index) in slides"
                :key="room.id"
                class="absolute inset-0 transition-opacity duration-1000 ease-out"
                :class="index === activeIndex ? 'z-10 opacity-100' : 'z-0 opacity-0 pointer-events-none'"
                :aria-hidden="index !== activeIndex"
            >
                <!-- Imagen o degradado de respaldo -->
                <img
                    v-if="!imageErrors[room.id] && room.images?.length"
                    :src="getImageUrl(room.images[0])"
                    :alt="`Habitación ${room.room_number} — ${formatType(room.type)}`"
                    class="h-full w-full object-cover object-center transition-transform ease-linear motion-reduce:transition-none motion-reduce:scale-100"
                    :class="index === activeIndex ? 'scale-105 duration-[7000ms]' : 'scale-100 duration-1000'"
                    @error="imageErrors[room.id] = true"
                />
                <div
                    v-else
                    class="flex h-full w-full items-center justify-center bg-linear-to-br from-slate-800 via-slate-900 to-sky-950"
                >
                    <i class="fa-solid fa-bed text-7xl text-slate-700"></i>
                </div>

                <!-- Oscurecido para legibilidad -->
                <div class="absolute inset-0 bg-linear-to-t from-slate-950/95 via-slate-950/45 to-slate-950/10"></div>

                <!-- Información de la habitación -->
                <div class="absolute inset-x-0 bottom-0">
                    <div class="mx-auto max-w-7xl px-4 pb-28 sm:px-6 sm:pb-32 lg:px-8">
                        <span
                            class="inline-flex items-center gap-2 rounded-full border border-white/20 bg-white/10 px-3 py-1 text-xs font-semibold uppercase tracking-wide text-white backdrop-blur-sm"
                        >
                            <i class="fa-solid fa-door-open text-sky-400"></i>
                            Habitación {{ room.room_number }}
                        </span>

                        <h1 class="mt-4 text-3xl font-bold text-white drop-shadow-lg sm:text-5xl">
                            {{ formatType(room.type) }}
                        </h1>

                        <p
                            v-if="room.description"
                            class="mt-3 max-w-2xl text-sm leading-relaxed text-slate-200 sm:text-base"
                        >
                            {{ room.description }}
                        </p>

                        <div class="mt-5 flex flex-wrap items-center gap-x-6 gap-y-2 text-sm font-medium text-slate-100 sm:text-base">
                            <span class="inline-flex items-center gap-2">
                                <i class="fa-solid fa-user-group text-sky-400"></i>
                                <span>{{ capacityLabel(room.capacity) }}</span>
                            </span>
                            <span class="inline-flex items-center gap-2">
                                <i class="fa-solid fa-tag text-sky-400"></i>
                                <span>{{ formatCurrency(room.price_per_night) }} / noche</span>
                            </span>
                        </div>

                        <div class="mt-6 flex flex-wrap gap-3">
                            <RouterLink
                                :to="`/rooms/${room.id}`"
                                class="inline-flex items-center gap-2 rounded-lg bg-sky-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-sky-500 transition-colors"
                            >
                                <span>Ver habitación</span>
                                <i class="fa-solid fa-arrow-right text-xs"></i>
                            </RouterLink>
                            <RouterLink
                                to="/rooms"
                                class="inline-flex items-center gap-2 rounded-lg border border-white/30 px-5 py-2.5 text-sm font-semibold text-white hover:bg-white/10 transition-colors"
                            >
                                <span>Todas las habitaciones</span>
                            </RouterLink>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Flechas (desktop) -->
            <template v-if="slides.length > 1">
                <button
                    type="button"
                    @click="prev"
                    aria-label="Habitación anterior"
                    class="absolute left-4 top-1/2 z-20 hidden h-11 w-11 -translate-y-1/2 items-center justify-center rounded-full border border-white/20 bg-slate-900/40 text-white backdrop-blur-sm hover:bg-sky-600 hover:border-sky-600 transition-colors sm:flex"
                >
                    <i class="fa-solid fa-chevron-left"></i>
                </button>
                <button
                    type="button"
                    @click="next"
                    aria-label="Siguiente habitación"
                    class="absolute right-4 top-1/2 z-20 hidden h-11 w-11 -translate-y-1/2 items-center justify-center rounded-full border border-white/20 bg-slate-900/40 text-white backdrop-blur-sm hover:bg-sky-600 hover:border-sky-600 transition-colors sm:flex"
                >
                    <i class="fa-solid fa-chevron-right"></i>
                </button>
            </template>

            <!-- Indicadores -->
            <div
                v-if="slides.length > 1"
                class="absolute bottom-6 left-1/2 z-20 flex -translate-x-1/2 items-center gap-2"
                role="tablist"
                aria-label="Seleccionar habitación"
            >
                <button
                    v-for="(room, index) in slides"
                    :key="`dot-${room.id}`"
                    type="button"
                    role="tab"
                    :aria-selected="index === activeIndex"
                    :aria-label="`Ir a la habitación ${room.room_number}`"
                    @click="goTo(index)"
                    class="h-1.5 rounded-full shadow-sm transition-all duration-300"
                    :class="index === activeIndex ? 'w-8 bg-sky-400' : 'w-2.5 bg-white/40 hover:bg-white/70'"
                ></button>
            </div>

            <!-- Habitación activa para lectores de pantalla -->
            <p class="sr-only" aria-live="polite">
                {{ activeRoom ? `Habitación ${activeRoom.room_number}, ${formatType(activeRoom.type)}, ${capacityLabel(activeRoom.capacity)}` : '' }}
            </p>
        </template>
    </section>

    <!-- Habitaciones destacadas -->
    <section v-if="!hasError" class="py-16 sm:py-20">
        <div class="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
            <!-- Encabezado -->
            <div class="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
                <div>
                    <span
                        class="inline-flex items-center gap-2 rounded-full bg-sky-100 px-3 py-1 text-xs font-semibold uppercase tracking-wide text-sky-700"
                    >
                        <i class="fa-solid fa-bed"></i>
                        Alojamiento
                    </span>
                    <h2 class="mt-3 text-2xl font-bold text-slate-800 sm:text-3xl">
                        Nuestras habitaciones
                    </h2>
                    <p class="mt-2 max-w-2xl text-sm text-slate-500 sm:text-base">
                        Elige la habitación ideal para tu estadía. Aprovecha nuestras ofertas
                        de temporada por tiempo limitado.
                    </p>
                </div>
                <RouterLink
                    to="/rooms"
                    class="inline-flex shrink-0 items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm font-semibold text-slate-600 transition-colors hover:bg-slate-100"
                >
                    <span>Ver todas</span>
                    <i class="fa-solid fa-arrow-right text-xs"></i>
                </RouterLink>
            </div>

            <!-- Cargando (esqueletos) -->
            <div
                v-if="isLoading"
                class="mt-10 grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3"
            >
                <div
                    v-for="n in 3"
                    :key="`skeleton-${n}`"
                    class="overflow-hidden rounded-2xl border border-slate-100 bg-white shadow-sm"
                >
                    <div class="aspect-[4/3] animate-pulse bg-slate-200"></div>
                    <div class="space-y-3 p-5">
                        <div class="h-4 w-1/2 animate-pulse rounded bg-slate-200"></div>
                        <div class="h-3 w-1/3 animate-pulse rounded bg-slate-100"></div>
                        <div class="h-3 w-full animate-pulse rounded bg-slate-100"></div>
                        <div class="h-9 w-full animate-pulse rounded-lg bg-slate-100"></div>
                    </div>
                </div>
            </div>

            <!-- Sin habitaciones -->
            <div
                v-else-if="availableRooms.length === 0"
                class="mt-10 rounded-2xl border border-slate-100 bg-white p-12 text-center shadow-sm"
            >
                <div
                    class="mx-auto flex h-14 w-14 items-center justify-center rounded-full bg-slate-100 text-2xl text-slate-400"
                >
                    <i class="fa-solid fa-bed"></i>
                </div>
                <h3 class="mt-4 text-base font-bold text-slate-800">
                    Aún no hay habitaciones disponibles
                </h3>
                <p class="mx-auto mt-1 max-w-md text-sm text-slate-500">
                    Estamos preparando nuevas opciones para tu próxima estadía. Vuelve pronto.
                </p>
            </div>

            <!-- Tarjetas -->
            <div
                v-else
                class="mt-10 grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3"
            >
                <article
                    v-for="room in availableRooms"
                    :key="`card-${room.id}`"
                    class="group flex flex-col overflow-hidden rounded-2xl border border-slate-100 bg-white shadow-sm transition-all duration-200 hover:-translate-y-1.5 hover:border-sky-200 hover:shadow-xl"
                >
                    <!-- Imagen -->
                    <div class="relative aspect-[4/3] overflow-hidden bg-slate-100">
                        <img
                            v-if="!imageErrors[room.id] && room.images?.length"
                            :src="getImageUrl(room.images[0])"
                            :alt="`Habitación ${room.room_number} — ${formatType(room.type)}`"
                            loading="lazy"
                            class="h-full w-full object-cover object-center transition-transform duration-500 group-hover:scale-105"
                            @error="imageErrors[room.id] = true"
                        />
                        <div
                            v-else
                            class="flex h-full w-full items-center justify-center bg-linear-to-br from-slate-200 to-slate-300"
                        >
                            <i class="fa-solid fa-bed text-5xl text-slate-400"></i>
                        </div>

                        <!-- Descuento de temporada -->
                        <span
                            v-if="getOffer(room)"
                            class="absolute left-3 top-3 inline-flex items-center gap-1.5 rounded-full bg-rose-600 px-3 py-1 text-xs font-bold text-white shadow-sm"
                        >
                            <i class="fa-solid fa-percent text-[10px]"></i>
                            {{ getOffer(room).discount }}% OFF
                        </span>

                        <!-- Número de habitación -->
                        <span
                            class="absolute right-3 top-3 inline-flex items-center gap-1.5 rounded-full border border-white/20 bg-slate-900/60 px-2.5 py-1 text-xs font-semibold text-white backdrop-blur-sm"
                        >
                            <i class="fa-solid fa-door-open text-sky-400"></i>
                            {{ room.room_number }}
                        </span>
                    </div>

                    <!-- Contenido -->
                    <div class="flex flex-1 flex-col p-5">
                        <div class="flex items-start justify-between gap-3">
                            <div>
                                <h3 class="text-base font-bold text-slate-800">
                                    {{ formatType(room.type) }}
                                </h3>
                                <p
                                    class="mt-1 inline-flex items-center gap-1.5 text-xs font-medium text-slate-500"
                                >
                                    <i class="fa-solid fa-user-group text-sky-600"></i>
                                    {{ capacityLabel(room.capacity) }}
                                </p>
                            </div>
                            <span
                                v-if="getOffer(room)"
                                class="inline-flex shrink-0 items-center gap-1 rounded-full border border-emerald-200 bg-emerald-50 px-2.5 py-0.5 text-[11px] font-semibold text-emerald-700"
                            >
                                <i class="fa-solid fa-tags text-[10px]"></i>
                                {{ getOffer(room).label }}
                            </span>
                        </div>

                        <p
                            v-if="room.description"
                            class="mt-3 line-clamp-2 text-sm leading-relaxed text-slate-500"
                        >
                            {{ room.description }}
                        </p>

                        <!-- Amenidades -->
                        <div v-if="room.amenities?.length" class="mt-4 flex flex-wrap gap-1.5">
                            <span
                                v-for="amenity in room.amenities.slice(0, 3)"
                                :key="amenity"
                                class="inline-flex items-center rounded-full border border-sky-200 bg-sky-50 px-2.5 py-0.5 text-[11px] font-medium text-sky-700"
                            >
                                {{ amenity }}
                            </span>
                            <span
                                v-if="room.amenities.length > 3"
                                class="inline-flex items-center rounded-full border border-slate-200 bg-slate-50 px-2.5 py-0.5 text-[11px] font-medium text-slate-500"
                            >
                                +{{ room.amenities.length - 3 }}
                            </span>
                        </div>

                        <!-- Precio y acción -->
                        <div
                            class="mt-5 flex items-end justify-between gap-3 border-t border-slate-100 pt-4"
                        >
                            <div>
                                <p
                                    v-if="getOffer(room)"
                                    class="text-xs text-slate-400 line-through"
                                >
                                    {{ formatCurrency(room.price_per_night) }}
                                </p>
                                <p class="text-lg font-bold text-slate-800">
                                    {{ formatCurrency(finalPrice(room)) }}
                                    <span class="text-xs font-medium text-slate-500">/noche</span>
                                </p>
                                <p
                                    v-if="getOffer(room)"
                                    class="text-[11px] font-semibold text-emerald-600"
                                >
                                    Ahorras {{ formatCurrency(savings(room)) }}
                                </p>
                            </div>
                            <RouterLink
                                :to="`/rooms/${room.id}`"
                                class="inline-flex items-center gap-2 rounded-lg bg-sky-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition-colors hover:bg-sky-700"
                            >
                                <span>Reservar</span>
                                <i class="fa-solid fa-arrow-right text-xs"></i>
                            </RouterLink>
                        </div>
                    </div>
                </article>
            </div>
        </div>
    </section>
</template>
