from fastapi import FastAPI, Response, status
import json
from pathlib import Path
from fastapi.middleware.cors import CORSMiddleware
from pymongo import MongoClient
from bson import json_util
from pydantic import BaseModel
from datetime import datetime

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# ------------------------------------ NUEVO MODELO DE DATOS ------------------------------------------  
class Platillo(BaseModel):
    id: int
    nombre: str | None = None  
    precio: float | None = None 

# ------------------------------------ FUNCIÓN DE PRUEBA -------------------------------------------------------
@app.get("/")
def leer_raiz():
    """ Función de prueba
    Mensaje de bienvenida para los usuarios
    """
    return {"mensaje": "¡Hola desde FastAPI"}

#------------------------------------ FUNCIÓN GET QUE LEE EL ARCHIVO JSON ------------------------------------------
@app.get("/getdata")
def leer_datos(response: Response):

    ruta_archivo = Path('menu.json')

    if ruta_archivo.is_file():
  
        with open(ruta_archivo, 'r', encoding='utf-8') as f:
            datos = json.load(f)
  
            return {
                "Mensaje":"Datos obtenidos con exito",
                "Datos":datos
            }
    # -------------------------------------------- ERROR 404 -----------------------------------------------------
    else:
        response.status_code = status.HTTP_404_NOT_FOUND
    
        return {
            "Mensaje": "No se pudieron extraer los precios, intente más tarde",
            "Datos":{}       
        }
# ------------------------------------ CONEXIÓN CON MONGODB COMPASS - LEER DATOS ------------------------------------------
@app.get("/getdatamdb")
def leer_datos_mdb(response: Response):

    client = MongoClient("mongodb://usuario_lectura:Danilee@localhost:27017/?authSource=menu_pwa")
    db = client["menu_pwa"]
    collection = db["platillos"]
 
    documentos = list(collection.find({
        "$or": [
            {"activo": True},
            {"activo": {"$exists": False}}
        ]
    }).sort("id", 1))
    
    if not documentos:
        response.status_code = status.HTTP_404_NOT_FOUND
        return {"error": "No se encontraron platillos activos"}
        
    return {
        "Mensaje": "Datos obtenidos con éxito desde MongoDB",
        "Datos": json.loads(json_util.dumps(documentos))}

# ------------------------------------ AGREGAR PLATILLO (MongoDB) ------------------------------------------
@app.put("/agregarPlatillo")
def insertar_datos_mdb(response: Response, platillo: Platillo): 

    client = MongoClient("mongodb://usuario_escritura:Danileeyescribe@localhost:27017/?authSource=menu_pwa")
    db = client["menu_pwa"]
    collection = db["platillos"]

    existe = collection.find_one({
        "id": platillo.id,
        "$or": [{"activo": True}, {"activo": {"$exists": False}}]
    })

    if existe:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return {"mensaje": f"El ID {platillo.id} ya existe en el menú."}

    respuesta= collection.insert_one({
    "id": platillo.id, 
    "nombre": platillo.nombre,
    "precio": platillo.precio,
    "activo": True,
    "fecha_actualizacion": datetime.now() 
})
    return {
            "mensaje": "Platillo agregado con éxito",
            "id": str(respuesta.inserted_id)
        }

# ------------------------------------ ACTUALIZAR PLATILLO (MongoDB) ------------------------------------------
@app.post("/actualizarPlatillo")
def actualizar_datos_mdb(response: Response, platillo: Platillo): 

    client = MongoClient("mongodb://usuario_escritura:Danileeyescribe@localhost:27017/?authSource=menu_pwa")
    db = client["menu_pwa"]
    collection = db["platillos"]

    platillo_actual = collection.find_one({"id": platillo.id, "activo": True})

    if not platillo_actual:
        response.status_code = status.HTTP_404_NOT_FOUND
        return {"mensaje": f"No se encontró un platillo activo con el ID {platillo.id}"}

    
    collection.update_one(
        {"_id": platillo_actual["_id"]},
        {"$set": {"activo": False, "fecha_actualizacion": datetime.now()}}
    )

    collection.insert_one({
        "id": platillo.id,
        "nombre": platillo.nombre,
        "precio": platillo.precio,
        "activo": True, 
        "fecha_actualizacion": datetime.now()
    })

    return {
        "mensaje": f"Platillo con ID {platillo.id} actualizado correctamente"
    }

# ------------------------------------ ELIMINAR PLATILLO (MongoDB) ------------------------------------------
@app.delete("/eliminarPlatillo")
def eliminar_datos_mdb(response: Response, platillo: Platillo):

    client = MongoClient("mongodb://usuario_escritura:Danileeyescribe@localhost:27017/?authSource=menu_pwa")
    db = client["menu_pwa"]
    collection = db["platillos"]

    resultado = collection.update_one(
        {"id": platillo.id}, 
        {"$set": {"activo": False}}
    )
    if resultado.matched_count > 0:
        return {"mensaje": f"Platillo con ID {platillo.id} se ha ocultado del menú correctamente"}
    else:
        response.status_code = status.HTTP_404_NOT_FOUND
        return {"mensaje": f"No se encontró ningún platillo con el ID {platillo.id}"}
        

