<script setup>
import { ref, computed, watch, onMounted } from 'vue';
import { fetchRooms } from '@/services/roomService';

const backendUrl = import.meta.env.VITE_BACKEND_URL || 'http://127.0.0.1:8000';

const rooms = ref([]);
const loading = ref(true);
const error = ref('');

// Filtros
const searchQuery = ref('');
const selectedType = ref('');
const minCapacity = ref('');
const selectedStatus = ref('');
const maxPrice = ref('');
const sortBy = ref('default');

// Paginación
const currentPage = ref(1);
const pageSize = 6;

const currencyFormatter = new Intl.NumberFormat('es-CO', {
    style: 'currency',
    currency: 'COP',
    maximumFractionDigits: 0,
});

const formatPrice = (value) => {
    const num = Number(value);
    return Number.isNaN(num) ? '$0' : currencyFormatter.format(num);
};

const getImageUrl = (images) => {
    if (!Array.isArray(images) || images.length === 0) return '';
    const first = images[0];
    if (!first) return '';
    return first.startsWith('http') ? first : `${backendUrl}${first}`;
};

const statusBadgeClass = (status) => {
    switch ((status || '').toLowerCase()) {
        case 'disponible':
            return 'bg-emerald-600 text-white ring-2 ring-white/90';
        case 'ocupada':
            return 'bg-amber-500 text-white ring-2 ring-white/90';
        case 'mantenimiento':
            return 'bg-red-600 text-white ring-2 ring-white/90';
        default:
            return 'bg-slate-700 text-white ring-2 ring-white/90';
    }
};

const statusIcon = (status) => {
    switch ((status || '').toLowerCase()) {
        case 'disponible':
            return 'fa-solid fa-circle-check';
        case 'ocupada':
            return 'fa-solid fa-clock';
        case 'mantenimiento':
            return 'fa-solid fa-screwdriver-wrench';
        default:
            return 'fa-solid fa-circle-info';
    }
};

const roomTypes = computed(() => {
    const map = new Map();
    for (const r of rooms.value) {
        const raw = (r.type || '').trim();
        if (!raw) continue;
        const key = raw.toLowerCase();
        if (!map.has(key)) {
            map.set(key, raw.charAt(0).toUpperCase() + raw.slice(1).toLowerCase());
        }
    }
    return Array.from(map.entries())
        .map(([value, label]) => ({ value, label }))
        .sort((a, b) => a.label.localeCompare(b.label));
});

const hasActiveFilters = computed(() => {
    return Boolean(
        searchQuery.value.trim() ||
            selectedType.value ||
            minCapacity.value ||
            selectedStatus.value ||
            maxPrice.value ||
            sortBy.value !== 'default'
    );
});

const filteredRooms = computed(() => {
    const query = searchQuery.value.trim().toLowerCase();
    const minCap = minCapacity.value ? Number(minCapacity.value) : 0;
    const maxP = maxPrice.value ? Number(maxPrice.value) : null;

    let result = rooms.value.filter((room) => {
        if (
            selectedType.value &&
            (room.type || '').trim().toLowerCase() !== selectedType.value
        ) {
            return false;
        }
        if (selectedStatus.value && room.status !== selectedStatus.value) return false;
        if (minCap && Number(room.capacity) < minCap) return false;
        if (maxP !== null && !Number.isNaN(maxP) && Number(room.price_per_night) > maxP) {
            return false;
        }

        if (query) {
            const amenitiesText = Array.isArray(room.amenities)
                ? room.amenities.join(' ').toLowerCase()
                : '';
            const matches =
                String(room.room_number || '').toLowerCase().includes(query) ||
                String(room.type || '').toLowerCase().includes(query) ||
                String(room.description || '').toLowerCase().includes(query) ||
                amenitiesText.includes(query);
            if (!matches) return false;
        }

        return true;
    });

    if (sortBy.value === 'price_asc') {
        result = [...result].sort(
            (a, b) => Number(a.price_per_night) - Number(b.price_per_night)
        );
    } else if (sortBy.value === 'price_desc') {
        result = [...result].sort(
            (a, b) => Number(b.price_per_night) - Number(a.price_per_night)
        );
    } else if (sortBy.value === 'capacity_desc') {
        result = [...result].sort((a, b) => Number(b.capacity) - Number(a.capacity));
    }

    return result;
});

const totalPages = computed(() => {
    return Math.max(1, Math.ceil(filteredRooms.value.length / pageSize));
});

const paginatedRooms = computed(() => {
    const start = (currentPage.value - 1) * pageSize;
    return filteredRooms.value.slice(start, start + pageSize);
});

const visiblePages = computed(() => {
    const total = totalPages.value;
    const pages = [];
    for (let i = 1; i <= total; i += 1) {
        pages.push(i);
    }
    return pages;
});

watch(
    [searchQuery, selectedType, minCapacity, selectedStatus, maxPrice, sortBy],
    () => {
        currentPage.value = 1;
    }
);

const clearFilters = () => {
    searchQuery.value = '';
    selectedType.value = '';
    minCapacity.value = '';
    selectedStatus.value = '';
    maxPrice.value = '';
    sortBy.value = 'default';
    currentPage.value = 1;
};

const goToPage = (page) => {
    if (page < 1 || page > totalPages.value) return;
    currentPage.value = page;
    window.scrollTo({ top: 0, behavior: 'smooth' });
};

const loadRooms = async () => {
    loading.value = true;
    error.value = '';
    try {
        const data = await fetchRooms({ limit: 100 });
        rooms.value = Array.isArray(data) ? data : [];
    } catch (err) {
        error.value =
            err?.response?.data?.detail ||
            'No se pudieron cargar las habitaciones. Intenta nuevamente.';
        rooms.value = [];
    } finally {
        loading.value = false;
    }
};

onMounted(() => {
    loadRooms();
});
</script>

<template>
    <div class="bg-slate-50 min-h-screen py-8 sm:py-10">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <!-- Encabezado -->
            <div class="mb-6 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
                <div>
                    <h1 class="text-2xl sm:text-3xl font-bold text-slate-800">
                        Nuestras Habitaciones
                    </h1>
                    <p class="text-sm text-slate-500 mt-1">
                        Explora todas las habitaciones disponibles y encuentra la ideal para tu estadía.
                    </p>
                </div>
                <div v-if="!loading && !error" class="text-xs font-semibold text-slate-500">
                    Mostrando
                    <span class="text-slate-800">{{ filteredRooms.length }}</span>
                    de
                    <span class="text-slate-800">{{ rooms.length }}</span>
                    habitaciones
                </div>
            </div>

            <!-- Barra de filtros -->
            <div class="rounded-2xl bg-white border border-slate-100 p-4 sm:p-6 shadow-sm mb-6">
                <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                    <!-- Búsqueda -->
                    <div>
                        <label
                            class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1"
                        >
                            Buscar
                        </label>
                        <div class="relative">
                            <i
                                class="fa-solid fa-magnifying-glass absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400 text-xs"
                            ></i>
                            <input
                                v-model="searchQuery"
                                type="text"
                                placeholder="Número, tipo, amenidad..."
                                class="w-full rounded-lg border border-slate-300 pl-9 pr-3.5 py-2 text-sm text-slate-800 placeholder:text-slate-400 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                            />
                        </div>
                    </div>

                    <!-- Tipo de habitación -->
                    <div>
                        <label
                            class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1"
                        >
                            Tipo de habitación
                        </label>
                        <select
                            v-model="selectedType"
                            class="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm text-slate-800 bg-white focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                        >
                            <option value="">Todos los tipos</option>
                            <option
                                v-for="type in roomTypes"
                                :key="type.value"
                                :value="type.value"
                            >
                                {{ type.label }}
                            </option>
                        </select>
                    </div>

                    <!-- Capacidad mínima -->
                    <div>
                        <label
                            class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1"
                        >
                            Capacidad mínima
                        </label>
                        <select
                            v-model="minCapacity"
                            class="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm text-slate-800 bg-white focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                        >
                            <option value="">Cualquier capacidad</option>
                            <option value="1">1+ persona</option>
                            <option value="2">2+ personas</option>
                            <option value="3">3+ personas</option>
                            <option value="4">4+ personas</option>
                            <option value="5">5+ personas</option>
                        </select>
                    </div>

                    <!-- Estado -->
                    <div>
                        <label
                            class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1"
                        >
                            Estado
                        </label>
                        <select
                            v-model="selectedStatus"
                            class="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm text-slate-800 bg-white focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                        >
                            <option value="">Todos los estados</option>
                            <option value="disponible">Disponible</option>
                            <option value="ocupada">Ocupada</option>
                            <option value="mantenimiento">Mantenimiento</option>
                        </select>
                    </div>

                    <!-- Precio máximo -->
                    <div>
                        <label
                            class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1"
                        >
                            Precio máximo (COP)
                        </label>
                        <input
                            v-model="maxPrice"
                            type="number"
                            min="0"
                            step="10000"
                            placeholder="Ej: 250000"
                            class="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm text-slate-800 placeholder:text-slate-400 focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                        />
                    </div>

                    <!-- Ordenar por -->
                    <div>
                        <label
                            class="block text-xs font-bold text-slate-700 uppercase tracking-wide mb-1"
                        >
                            Ordenar por
                        </label>
                        <select
                            v-model="sortBy"
                            class="w-full rounded-lg border border-slate-300 px-3.5 py-2 text-sm text-slate-800 bg-white focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-200"
                        >
                            <option value="default">Orden predeterminado</option>
                            <option value="price_asc">Menor a mayor precio</option>
                            <option value="price_desc">Mayor a menor precio</option>
                            <option value="capacity_desc">Mayor capacidad</option>
                        </select>
                    </div>
                </div>

                <div v-if="hasActiveFilters" class="mt-4 flex justify-end">
                    <button
                        type="button"
                        @click="clearFilters"
                        class="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-50 transition-colors"
                    >
                        <i class="fa-solid fa-rotate-left"></i>
                        Limpiar filtros
                    </button>
                </div>
            </div>

            <!-- Estado de carga -->
            <div
                v-if="loading"
                class="rounded-2xl bg-white border border-slate-100 p-12 text-center shadow-sm"
            >
                <i class="fa-solid fa-circle-notch fa-spin text-sky-600 text-3xl mb-3"></i>
                <p class="text-sm text-slate-500">Cargando habitaciones...</p>
            </div>

            <!-- Estado de error -->
            <div
                v-else-if="error"
                class="rounded-2xl bg-white border border-red-200 p-8 text-center shadow-sm"
            >
                <i class="fa-solid fa-circle-exclamation text-red-500 text-3xl mb-3"></i>
                <p class="text-sm font-medium text-red-600 mb-4">{{ error }}</p>
                <button
                    type="button"
                    @click="loadRooms"
                    class="inline-flex items-center gap-2 rounded-lg bg-sky-600 px-4 py-2 text-sm font-semibold text-white shadow-sm hover:bg-sky-700 transition-colors"
                >
                    <i class="fa-solid fa-rotate-right"></i>
                    Reintentar
                </button>
            </div>

            <!-- Sin resultados -->
            <div
                v-else-if="filteredRooms.length === 0"
                class="rounded-2xl bg-white border border-slate-100 p-12 text-center shadow-sm"
            >
                <i class="fa-solid fa-bed text-slate-300 text-4xl mb-3"></i>
                <h2 class="text-base font-bold text-slate-800">
                    No se encontraron habitaciones
                </h2>
                <p class="text-sm text-slate-500 mt-1 mb-4">
                    Prueba ajustando los filtros de búsqueda para ver más opciones.
                </p>
                <button
                    v-if="hasActiveFilters"
                    type="button"
                    @click="clearFilters"
                    class="inline-flex items-center gap-2 rounded-lg bg-sky-600 px-4 py-2 text-sm font-semibold text-white shadow-sm hover:bg-sky-700 transition-colors"
                >
                    <i class="fa-solid fa-filter-circle-xmark"></i>
                    Limpiar filtros
                </button>
            </div>

            <!-- Grilla de habitaciones -->
            <div v-else>
                <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
                    <article
                        v-for="room in paginatedRooms"
                        :key="room.id"
                        class="group rounded-2xl bg-white border border-slate-100 shadow-sm overflow-hidden transition-all duration-200 hover:-translate-y-1 hover:shadow-lg hover:border-sky-200 flex flex-col"
                    >
                        <!-- Imagen -->
                        <div class="relative h-52 bg-slate-100 overflow-hidden">
                            <img
                                v-if="getImageUrl(room.images)"
                                :src="getImageUrl(room.images)"
                                :alt="`Habitación ${room.room_number}`"
                                class="h-full w-full object-cover transition-transform duration-300 group-hover:scale-105"
                            />
                            <div
                                v-else
                                class="h-full w-full flex flex-col items-center justify-center text-slate-400"
                            >
                                <i class="fa-solid fa-bed text-3xl mb-1"></i>
                                <span class="text-xs">Sin imagen</span>
                            </div>

                            <!-- Estado -->
                            <span
                                :class="statusBadgeClass(room.status)"
                                class="absolute top-3 right-3 inline-flex items-center gap-1.5 rounded-full px-3 py-1.5 text-xs font-bold capitalize shadow-md"
                            >
                                <i :class="statusIcon(room.status)"></i>
                                {{ room.status }}
                            </span>
                        </div>

                        <!-- Contenido -->
                        <div class="p-5 flex-1 flex flex-col">
                            <div class="flex items-center justify-between gap-2 mb-2">
                                <span
                                    class="inline-flex items-center rounded-full bg-sky-50 border border-sky-200 px-2.5 py-0.5 text-xs font-semibold text-sky-700"
                                >
                                    {{ room.type }}
                                </span>
                                <span class="text-xs text-slate-500 flex items-center gap-1">
                                    <i class="fa-solid fa-users text-slate-400"></i>
                                    {{ room.capacity }}
                                    {{ Number(room.capacity) === 1 ? 'persona' : 'personas' }}
                                </span>
                            </div>

                            <h2 class="text-base font-bold text-slate-800">
                                Habitación #{{ room.room_number }}
                            </h2>

                            <p class="text-sm text-slate-500 mt-1 line-clamp-2 flex-1">
                                {{ room.description || 'Habitación equipada para una estadía cómoda y placentera.' }}
                            </p>

                            <!-- Amenidades -->
                            <div
                                v-if="Array.isArray(room.amenities) && room.amenities.length"
                                class="mt-3 flex flex-wrap gap-1.5"
                            >
                                <span
                                    v-for="(amenity, idx) in room.amenities.slice(0, 3)"
                                    :key="idx"
                                    class="inline-flex items-center rounded-full bg-slate-100 px-2.5 py-0.5 text-xs font-medium text-slate-600"
                                >
                                    {{ amenity }}
                                </span>
                                <span
                                    v-if="room.amenities.length > 3"
                                    class="inline-flex items-center rounded-full bg-sky-50 px-2.5 py-0.5 text-xs font-medium text-sky-700"
                                >
                                    +{{ room.amenities.length - 3 }}
                                </span>
                            </div>

                            <!-- Pie de tarjeta -->
                            <div
                                class="mt-4 pt-4 border-t border-slate-100 flex items-center justify-between gap-3"
                            >
                                <div>
                                    <span class="text-base font-bold text-slate-800">
                                        {{ formatPrice(room.price_per_night) }}
                                    </span>
                                    <span class="text-xs text-slate-400"> / noche</span>
                                </div>

                                <router-link
                                    :to="`/rooms/${room.id}`"
                                    class="inline-flex items-center justify-center gap-1.5 rounded-lg bg-sky-600 px-3.5 py-2 text-xs font-semibold text-white shadow-sm hover:bg-sky-700 transition-colors"
                                >
                                    Ver detalle
                                    <i class="fa-solid fa-arrow-right"></i>
                                </router-link>
                            </div>
                        </div>
                    </article>
                </div>

                <!-- Paginación -->
                <div
                    v-if="totalPages > 1"
                    class="mt-8 flex flex-wrap items-center justify-center gap-2"
                >
                    <button
                        type="button"
                        :disabled="currentPage === 1"
                        @click="goToPage(currentPage - 1)"
                        class="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                    >
                        <i class="fa-solid fa-chevron-left"></i>
                        Anterior
                    </button>

                    <button
                        v-for="page in visiblePages"
                        :key="page"
                        type="button"
                        @click="goToPage(page)"
                        :class="
                            page === currentPage
                                ? 'bg-sky-600 text-white border-sky-600 shadow-sm'
                                : 'bg-white text-slate-700 border-slate-200 hover:bg-slate-50'
                        "
                        class="rounded-lg border px-3.5 py-2 text-xs font-semibold transition-colors"
                    >
                        {{ page }}
                    </button>

                    <button
                        type="button"
                        :disabled="currentPage === totalPages"
                        @click="goToPage(currentPage + 1)"
                        class="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                    >
                        Siguiente
                        <i class="fa-solid fa-chevron-right"></i>
                    </button>
                </div>
            </div>
        </div>
    </div>
</template>
