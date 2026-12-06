self.addEventListener('install', (event) => {
  console.log('Service Worker instalado');
});

self.addEventListener('message', (event) => {
  if (event.data && event.data.type === 'MOSTRAR_NOTIFICACION') {
    const { titulo, cuerpo } = event.data;
    self.registration.showNotification(titulo, {
      body: cuerpo,
      icon: './logo_192.png'
    });
  }
});