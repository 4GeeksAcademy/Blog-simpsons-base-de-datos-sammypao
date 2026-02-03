"""
This module takes care of starting the API Server, Loading the DB and Adding the endpoints
"""
import os
from flask import Flask, request, jsonify, url_for, abort 
from flask_migrate import Migrate
from flask_cors import CORS
from utils import APIException, generate_sitemap
from admin import setup_admin
from models import db, User, Character


app = Flask(__name__)
app.url_map.strict_slashes = False

db_url = os.getenv("DATABASE_URL")
if db_url is not None:
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url.replace("postgres://", "postgresql://")
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:////tmp/test.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

MIGRATE = Migrate(app, db)
db.init_app(app)
CORS(app)
setup_admin(app)

@app.errorhandler(APIException)
def handle_invalid_usage(error):
    return jsonify(error.to_dict()), error.status_code

@app.route('/')
def sitemap():
    return generate_sitemap(app)



# 1. GET: Traer todos los usuarios
@app.route('/users', methods=['GET'])
def get_users():
    try:
        users = User.query.all()
        
        return jsonify([user.serialize() for user in users]), 200
    except Exception as e:
        return jsonify({"error": "Error al obtener usuarios"}), 500

# 2. GET: Traer un usuario por su ID
@app.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    user = User.query.get(user_id)
    if user is None:
        
        abort(404, description=f"Usuario con id {user_id} no encontrado")  
    
    return jsonify(user.serialize()), 200 

# 3. POST: Crear un nuevo usuario
@app.route('/users', methods=['POST']) 
def create_user():
    body = request.get_json()
    if not body:
        abort(400, description="El body no puede estar vacío")


    required_fields = ['email', 'password', 'first_name', 'last_name', 'username']
    for field in required_fields:
        if field not in body or not body[field]:
            abort(400, description=f"El campo '{field}' es obligatorio")


    if User.query.filter_by(email=body['email']).first():
        abort(409, description="Ya existe un usuario con este email")
    

    if User.query.filter_by(username=body['username']).first():
        abort(409, description="Ya existe un usuario con este nombre de usuario")

    try:
        new_user = User(
            email=body['email'],
            password=body['password'],
            first_name=body['first_name'],
            last_name=body['last_name'],
            username=body['username'] 
        )
        db.session.add(new_user)
        db.session.commit()
        return jsonify(new_user.serialize()), 201 
    except Exception as e:
        db.session.rollback()
        abort(500, description=f"Error al crear el usuario: {str(e)}")

# 4. PUT: Editar un usuario existente
@app.route('/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    user = User.query.get(user_id)
    if user is None:
        abort(404, description=f"Usuario con id {user_id} no encontrado")  

    body = request.get_json()
    if not body:
        abort(400, description="El body no puede estar vacío")


    if "email" in body and body["email"] != user.email:
        if User.query.filter_by(email=body["email"]).first():
            abort(409, description="Ya existe un usuario con ese email")
        user.email = body["email"]    
    

    if "first_name" in body:
        user.first_name = body["first_name"]
    if "last_name" in body:
        user.last_name = body["last_name"]
    if "username" in body:

        user.username = body["username"]
    
    try:
        db.session.commit() 
        return jsonify(user.serialize()), 200
    except Exception as e:
        db.session.rollback()
        abort(500, description="Error al actualizar usuario")

# 5. DELETE: Borrar un usuario
@app.route('/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    user = User.query.get(user_id)
    if user is None:
        abort(404, description=f"Usuario con id {user_id} no encontrado")

    try:
        db.session.delete(user)
        db.session.commit()
        return jsonify({"msg": "Usuario eliminado exitosamente"}), 200
    except Exception as e:
        db.session.rollback()
        abort(500, description="Error al eliminar usuario")

# -----------------------------------------------------------

# 1,2. GET: Traer todos los personajes 
@app.route('/characters', methods=['GET'])
def get_characters():
    all_characters = Character.query.all()

    return jsonify([character.serialize() for character in all_characters]), 200


# 2.2 GET: Traer un personaje por ID
@app.route('/characters/<int:character_id>', methods=['GET'])
def get_character(character_id):
    character = Character.query.get(character_id)
    
    if character is None:
        abort(404, description=f"Personaje con id {character_id} no encontrado")
        
    return jsonify(character.serialize()), 200


# 3.3 POST: Crear un nuevo personaje
@app.route('/characters', methods=['POST'])
def create_character():
    body = request.get_json()
    

    if not body:
        abort(400, description="El cuerpo de la petición no puede estar vacío")
    if 'name' not in body:
        abort(400, description="El campo 'name' es obligatorio")

    exists = Character.query.filter_by(name=body['name']).first()
    if exists:
        abort(409, description=f"El personaje '{body['name']}' ya existe")

    try:
        new_character = Character(
            name=body['name'],

            description=body.get('description', None) 
        )
        db.session.add(new_character)
        db.session.commit()
        
        return jsonify(new_character.serialize()), 201
        
    except Exception as e:
        db.session.rollback()
        abort(500, description=f"Error al crear el personaje: {str(e)}")



# 4.4 PUT: Editar un personaje existente
@app.route('/characters/<int:character_id>', methods=['PUT'])
def update_character(character_id):
    character = Character.query.get(character_id)
    
    if character is None:
        abort(404, description=f"Personaje con id {character_id} no encontrado")

    body = request.get_json()
    
    if 'name' in body:
        character.name = body['name']
    if 'description' in body:
        character.description = body['description']
        
    try:
        db.session.commit()
        return jsonify(character.serialize()), 200
    except Exception as e:
        db.session.rollback()
        abort(500, description=f"Error al actualizar el personaje: {str(e)}")


# 5.5 DELETE: Borrar un personaje
@app.route('/characters/<int:character_id>', methods=['DELETE'])
def delete_character(character_id):
    character = Character.query.get(character_id)
    
    if character is None:
        abort(404, description=f"Personaje con id {character_id} no encontrado")
        
    try:
        db.session.delete(character)
        db.session.commit()
        return jsonify({"msg": "Personaje y sus favoritos asociados eliminados"}), 200
    except Exception as e:
        db.session.rollback()
        abort(500, description=f"Error eliminando el personaje: {str(e)}")






if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=PORT, debug=False)