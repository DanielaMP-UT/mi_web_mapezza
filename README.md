# Aplicación Web Responsiva - MAPEZZA
Este proyecto consiste en el desarrollo y despliegue de una aplicación web sencilla y responsiva para el menú de un restaurante denominado **MAPEZZA**. La aplicación ahora cuenta la integración de  una base de datos MongoDB para la gestión dinámica de los platillos y una página personalizada para el manejo de errores 404.

## Instrucciones para ejecutar el proyecto

### 1. Clonar el repositorio.
   
### 2. Abre el proyecto en Visual Studio Code o en el editor de código de tu preferencia.

### 3. Abre una terminal en la raíz del proyecto y ejecuta los siguientes comandos:

 #### Construir la imagen.
    docker compose build

 #### Levantar el contenedor.
    docker compose up -d

  #### Comprobar estado del contenedor.
    docker compose ps



### 4. Ejecución de ambas versiones - Estática y Dinámica:
Esta aplicación cuenta con diferentes versiones desarrolladas evolutivamente: una **estática** (con platillos codificados en HTML) y versiones **dinámicas** que consumen datos desde un archivo JSON local o una base de datos **MongoDB** con manejo seguro de errores HTTP.

   ### Acceso a las Versiones Web
   Asegúrate de tener Docker corriendo e iniciar el contenedor previamente construido.
   Una vez iniciado el contenedor, abre tu navegador e ingresa a las siguientes direcciones según la versión que desees visualizar:

   #### Versión Estática (Versión Base)
   URL: ```http://localhost:8081```(o ```http://localhost:8081/index.html```)

   #### Versión Dinámica (Consumo básico de JSON)
   URL: ```http://localhost:8081/index_v1.html```

   #### Versión Dinámica v2 (Consumo JSON con petición segura y control de Error 404)
   URL: ```http://localhost:8081/index_v2.html```

   #### Versión Dinámica v3 (Consumo desde MongoDB con petición segura)
   URL: ```http://localhost:8081/index_v3.html```

   #### Versión de Gestión Administrativa y PWA v4 (CRUD + Notificaciones)
   URL: ```http://localhost:8081/index_v4.html```


## Comportamiento de la Aplicación
El backend está desarrollado en **FastAPI** y expone los siguientes endpoints para la consulta de información:

* `GET /getdata`: Lee la información del menú desde el archivo local `menu.json`. En caso de no encontrar el recurso o fallar la lectura, retorna un código de estado HTTP **404 Not Found**.

* `GET /getdatamdb`: Se conecta a la base de datos en **MongoDB** (`menu_pwa`), consulta la colección de platillos (`platillos`), convierte los documentos BSON/JSON e incluye control de respuestas de error.

* `PUT /agregarPlatillo`: Inserta un nuevo platillo en MongoDB (valida que el ID no exista).

* `POST /actualizarPlatillo`: Archiva el platillo anterior (activo: false) y crea uno nuevo con los datos actualizados (activo: true).

* `DELETE /eliminarPlatillo`: Realiza una eliminación lógica, cambiando el estado del platillo a activo: false para ocultarlo del menú sin borrar el historial.

### Cómo probar el manejo de errores HTTP 404
   La aplicación cuenta con mecanismos de resiliencia tanto en el backend (FastAPI) como en el frontend (`peticionSegura`). Para verificar el comportamiento ante una falla 404, se pueden seguir estos pasos:

   #### Opción 1. Probar Error 404 en la API basada en JSON (`/getdata`)
   1. Abre el archivo `mi_api/main.py`.
   2. En la función `leer_datos()`, cambia la ruta del archivo por un nombre inexistente:
      ```python
      # Cambiar:
      ruta_archivo = Path('menu.json')
      # Por:
      ruta_archivo = Path('otro_nombre.json')

   #### Opción 2. Probar Error 404 en la API basada en MongoDB
   1. Abre el archivo `mi_api/main.py`.
   2. En la función `leer_datos()`, cambia la colección objetivo por una colección vacía o inexistente:
   
      ```python
      # Cambiar:
      collection = db["platillos"]
      # Por:
      collection = db["otro_nombre"]

### Uso de Live Server
Durante el desarrollo, se utilizó la extensión Live Server de Visual Studio Code para visualizar los cambios en tiempo real. Sin embargo, la aplicación no depende de Live Server para funcionar.

Live Server es una herramienta de desarrollo que levanta un servidor local temporal y recarga la página automáticamente al guardar cambios. Es útil para el programador, pero no es un servidor de producción.

Un servidor web (como Apache, Nginx, Docker o el módulo http.server de Python) es el encargado de entregar los archivos al usuario final. Cualquier usuario puede acceder a la aplicación si esta se aloja en un servidor web real, sin necesidad de tener Live Server instalado.

**Demostración**
Para comprobar la independencia de Live Server, se detiene dicha extensión y se levanta un servidor HTTP básico utilizando Python desde la terminal:
   ```bash
   cd mi_app
   python -m http.server 5500
   ```

