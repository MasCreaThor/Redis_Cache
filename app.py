from flask import Flask, jsonify
from flask_pymongo import PyMongo
from flask_redis import FlaskRedis
import json

app = Flask(__name__)

app.config["MONGO_URI"] = "mongodb://localhost:27017/municipio"
mongo = PyMongo(app)

app.config["REDIS_URL"] = "redis://localhost:6379/12"
redis_client = FlaskRedis(app)

@app.route('/')
def home():
    return "200"

@app.route('/pueblos/<nombre>', methods=['GET'])
def obtener_pueblo(nombre):

    if (pueblo_cache := redis_client.get(nombre)) is not None:
        return jsonify({"origen": "redis", "datos": json.loads(pueblo_cache)})

    pueblo = mongo.db.pueblos.find_one({"nombre": nombre}, {"_id": 0})

    if pueblo:
        redis_client.set(nombre, json.dumps(pueblo), ex=100)
        return jsonify({"origen": "mongodb", "datos": pueblo})

    return jsonify({"error": "Pueblo no encontrado"}), 404


if __name__ == '__main__':
    app.run(debug=True)
