// Service Worker para modo offline (RNF-003)
const CACHE_NAME = 'botscore-v1';
const urlsToCache = [
    '/',
    '/static/css/style.css',
    '/static/js/script.js',
    '/static/js/cronometro.js',
    '/static/js/sumula.js',
];

// Instalação do Service Worker
self.addEventListener('install', event => {
    event.waitUntil(
        caches.open(CACHE_NAME)
            .then(cache => {
                console.log('Cache aberto');
                return cache.addAll(urlsToCache);
            })
    );
});

// Ativação
self.addEventListener('activate', event => {
    event.waitUntil(
        caches.keys().then(cacheNames => {
            return Promise.all(
                cacheNames.map(cacheName => {
                    if (cacheName !== CACHE_NAME) {
                        console.log('Removendo cache antigo:', cacheName);
                        return caches.delete(cacheName);
                    }
                })
            );
        })
    );
});

// Interceptar requisições
self.addEventListener('fetch', event => {
    event.respondWith(
        caches.match(event.request)
            .then(response => {
                // Cache hit - retornar resposta do cache
                if (response) {
                    return response;
                }

                // Clonar a requisição
                const fetchRequest = event.request.clone();

                return fetch(fetchRequest).then(response => {
                    // Verificar se é uma resposta válida
                    if (!response || response.status !== 200 || response.type !== 'basic') {
                        return response;
                    }

                    // Clonar a resposta
                    const responseToCache = response.clone();

                    caches.open(CACHE_NAME)
                        .then(cache => {
                            cache.put(event.request, responseToCache);
                        });

                    return response;
                }).catch(() => {
                    // Se falhar, tentar retornar do cache
                    return caches.match(event.request);
                });
            })
    );
});

// Sincronização em background
self.addEventListener('sync', event => {
    if (event.tag === 'sync-sumula') {
        event.waitUntil(syncSumula());
    }
});

async function syncSumula() {
    // Sincronizar dados da súmula quando voltar online
    const cache = await caches.open('sumula-offline');
    const requests = await cache.keys();

    for (const request of requests) {
        try {
            const response = await cache.match(request);
            const data = await response.json();

            // Enviar para o servidor
            await fetch('/api/mobile/sumulas/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${data.token}`
                },
                body: JSON.stringify(data.sumula)
            });

            // Remover do cache após sincronizar
            await cache.delete(request);
        } catch (error) {
            console.error('Erro ao sincronizar:', error);
        }
    }
}
