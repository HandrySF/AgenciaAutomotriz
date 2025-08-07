from pymongo import MongoClient 
from pymongo.errors import ConnectionFailure

class MongoDB:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._connect()
        return cls._instance

    def _connect(self):
        try:
            # URI de conexión a MongoDB Atlas (actualiza con tu contraseña real)
            uri = "mongodb+srv://HandryAdmin:Admin-0306@cluster0.jymxnj3.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"
            
            self.client = MongoClient(uri)
            
            # Selecciona la base de datos (debes asegurarte de que este nombre exista o lo cree tu código)
            self.db = self.client["automotriz"]

            print("✅ Conexión a MongoDB Atlas establecida")
        except ConnectionFailure as e:
            print(f"❌ Error de conexión: {e}")
            raise

    def get_db(self):
        return self.db

    def close(self):
        if self.client:
            self.client.close()
            print("🔌 Conexión cerrada")
