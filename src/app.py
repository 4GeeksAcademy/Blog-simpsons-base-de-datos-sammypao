"""
This module takes care of starting the API Server, Loading the DB and Adding the endpoints
"""
import os
from flask import Flask, request, jsonify, url_for, abort 
from flask_migrate import Migrate
from flask_cors import CORS
from utils import APIException, generate_sitemap
from admin import setup_admin
from models import db, User, Character, Episode, Location, FavoriteCharacter, FavoriteEpisode, FavoriteLocation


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

    # CORREGIDO: Eliminado 'username' de la lista
    required_fields = ['email', 'password', 'first_name', 'last_name']
    for field in required_fields:
        if field not in body or not body[field]:
            abort(400, description=f"El campo '{field}' es obligatorio")

    if User.query.filter_by(email=body['email']).first():
        abort(409, description="Ya existe un usuario con este email")
    


    try:
        new_user = User(
            email=body['email'],
            password=body['password'],
            first_name=body['first_name'],
            last_name=body['last_name']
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


# -----------------------------------------------------------


# 1.3 GET: Traer todos los episodios
@app.route('/episodes', methods=['GET'])
def get_episodes():
    all_episodes = Episode.query.all()

    return jsonify([episode.serialize() for episode in all_episodes]), 200


# 2.3 GET: Traer un episodio específico por ID
@app.route('/episodes/<int:episode_id>', methods=['GET'])
def get_episode(episode_id):
    episode = Episode.query.get(episode_id)
    
    if episode is None:
        abort(404, description=f"Episodio con ID {episode_id} no encontrado")
        
    return jsonify(episode.serialize()), 200


# 3.3 POST: Crear un nuevo episodio
@app.route('/episodes', methods=['POST'])
def create_episode():
    body = request.get_json()
    
    if not body:
        abort(400, description="El cuerpo de la petición no puede estar vacío")
    if 'title' not in body:
        abort(400, description="El campo 'title' es obligatorio")


    exists = Episode.query.filter_by(title=body['title']).first()
    if exists:
        abort(409, description=f"El episodio '{body['title']}' ya existe")

    try:
        new_episode = Episode(
            title=body['title'],
            
            release_date=body.get('release_date', None),
            director=body.get('director', None)
        )
        db.session.add(new_episode)
        db.session.commit()
        
        return jsonify(new_episode.serialize()), 201
        
    except Exception as e:
        db.session.rollback()
        abort(500, description=f"Error al crear el episodio: {str(e)}")



# 4.3 PUT: Editar un episodio existente
@app.route('/episodes/<int:episode_id>', methods=['PUT'])
def update_episode(episode_id):
    episode = Episode.query.get(episode_id)
    
    if episode is None:
        abort(404, description=f"Episodio con ID {episode_id} no encontrado")

    body = request.get_json()

    if 'title' in body:
        episode.title = body['title']
    if 'release_date' in body:
        episode.release_date = body['release_date']
    if 'director' in body:
        episode.director = body['director']
        
    try:
        db.session.commit()
        return jsonify(episode.serialize()), 200
    
    except Exception as e:

        db.session.rollback()
        abort(500, description=f"Error actualizando el episodio: {str(e)}")
        

# 5.3 DELETE: Borrar un episodio
@app.route('/episodes/<int:episode_id>', methods=['DELETE'])
def delete_episode(episode_id):
    episode = Episode.query.get(episode_id)
    
    if episode is None:
        abort(404, description=f"Episodio con ID {episode_id} no encontrado")
        
    try:
        db.session.delete(episode)
        db.session.commit()
        return jsonify({"msg": "Episodio eliminado correctamente"}), 200
    except Exception as e:
        db.session.rollback()
        abort(500, description=f"Error eliminando el episodio: {str(e)}")


# -------------------------------------------

# 1.4 GET: Traer todas las localizaciones
@app.route('/locations', methods=['GET'])
def get_locations():
    all_locations = Location.query.all()
    return jsonify([loc.serialize() for loc in all_locations]), 200


# 2.4 GET: Traer una localización por ID
@app.route('/locations/<int:location_id>', methods=['GET'])
def get_location(location_id):
    location = Location.query.get(location_id)
    
    if location is None:
        abort(404, description=f"Localización con ID {location_id} no encontrada")
        
    return jsonify(location.serialize()), 200

# 3.4 POST: Crear una nueva localización
@app.route('/locations', methods=['POST'])
def create_location():
    body = request.get_json()
    

    if not body:
        abort(400, description="El cuerpo de la petición no puede estar vacío")
    if 'name' not in body:
        abort(400, description="El campo 'name' es obligatorio")


    exists = Location.query.filter_by(name=body['name']).first()
    if exists:
        abort(409, description=f"La localización '{body['name']}' ya existe")

    try:
        new_location = Location(
            name=body['name'],
            type=body.get('type', None),     
            address=body.get('address', None) 
        )
        db.session.add(new_location)
        db.session.commit()
        
        return jsonify(new_location.serialize()), 201
        
    except Exception as e:
        db.session.rollback()
        abort(500, description=f"Error al crear la localización: {str(e)}")


# 4.4 PUT: Editar una localización existente
@app.route('/locations/<int:location_id>', methods=['PUT'])
def update_location(location_id):
    location = Location.query.get(location_id)
    
    if location is None:
        abort(404, description=f"Localización con ID {location_id} no encontrada")

    body = request.get_json()
    
    if 'name' in body:
        location.name = body['name']
    if 'type' in body:
        location.type = body['type']
    if 'address' in body:
        location.address = body['address']
        
    try:
        db.session.commit()
        return jsonify(location.serialize()), 200
    except Exception as e:
        db.session.rollback()
        abort(500, description="Error actualizando la localización")

# 5.4 DELETE: Borrar una localización
@app.route('/locations/<int:location_id>', methods=['DELETE'])
def delete_location(location_id):
    location = Location.query.get(location_id)
    
    if location is None:
        abort(404, description=f"Localización con ID {location_id} no encontrada")
        
    try:
        db.session.delete(location)
        db.session.commit()
        return jsonify({"msg": "Localización eliminada correctamente"}), 200
    except Exception as e:
        db.session.rollback()
        abort(500, description=f"Error eliminando la localización: {str(e)}")


# -----------------------------------------------------------
# ENDPOINTS DE FAVORITOS (Personajes)
# -----------------------------------------------------------

# 1. POST: Añadir un personaje favorito a un usuario
@app.route('/users/<int:user_id>/favorites/characters/<int:character_id>', methods=['POST'])
def add_favorite_character(user_id, character_id):
    
    user = User.query.get(user_id)
    if user is None:
        abort(404, description="Usuario no encontrado")


    character = Character.query.get(character_id)
    if character is None:
        abort(404, description="Personaje no encontrado")


    existing_favorite = FavoriteCharacter.query.filter_by(
        user_id=user_id, 
        character_id=character_id
    ).first()

    if existing_favorite:
        abort(400, description="Este usuario ya tiene este personaje en favoritos")

    try:
        
        new_favorite = FavoriteCharacter(user_id=user_id, character_id=character_id)
        db.session.add(new_favorite)
        db.session.commit()
        
        return jsonify(new_favorite.serialize()), 201
    except Exception as e:
        db.session.rollback()
        abort(500, description=f"Error al añadir favorito: {str(e)}")


# 2. DELETE: Eliminar un personaje favorito de un usuario
@app.route('/users/<int:user_id>/favorites/characters/<int:character_id>', methods=['DELETE'])
def delete_favorite_character(user_id, character_id):

    favorite = FavoriteCharacter.query.filter_by(
        user_id=user_id, 
        character_id=character_id
    ).first()

    if favorite is None:
        abort(404, description="El favorito no existe (o ya fue eliminado)")

    try:
        
        db.session.delete(favorite)
        db.session.commit()
        return jsonify({"msg": "Personaje eliminado de favoritos exitosamente"}), 200
    except Exception as e:
        db.session.rollback()
        abort(500, description=f"Error al eliminar favorito: {str(e)}")


# -----------------------------------------------------------
# ENDPOINTS DE FAVORITOS (Episodios)

# 1. POST: Añadir episodio favorito
@app.route('/users/<int:user_id>/favorites/episodes/<int:episode_id>', methods=['POST'])
def add_favorite_episode(user_id, episode_id):
    user = User.query.get(user_id)
    episode = Episode.query.get(episode_id)

    if not user:
        abort(404, description="Usuario no encontrado")
    if not episode:
        abort(404, description="Episodio no encontrado")

    existing = FavoriteEpisode.query.filter_by(user_id=user_id, episode_id=episode_id).first()
    if existing:
        abort(400, description="Este episodio ya está en favoritos")

    try:
        new_fav = FavoriteEpisode(user_id=user_id, episode_id=episode_id)
        db.session.add(new_fav)
        db.session.commit()
        return jsonify(new_fav.serialize()), 201
    except Exception as e:
        db.session.rollback()
        abort(500, description=f"Error al añadir favorito: {str(e)}")


# 2. DELETE: Eliminar episodio favorito
@app.route('/users/<int:user_id>/favorites/episodes/<int:episode_id>', methods=['DELETE'])
def delete_favorite_episode(user_id, episode_id):
    favorite = FavoriteEpisode.query.filter_by(user_id=user_id, episode_id=episode_id).first()

    if not favorite:
        abort(404, description="Favorito no encontrado")

    try:
        db.session.delete(favorite)
        db.session.commit()
        return jsonify({"msg": "Episodio eliminado de favoritos"}), 200
    except Exception as e:
        db.session.rollback()
        abort(500, description=f"Error al eliminar favorito: {str(e)}")


# ENDPOINTS DE FAVORITOS (Localizaciones)
# -----------------------------------------------------------

# 1. POST: Añadir localización favorita
@app.route('/users/<int:user_id>/favorites/locations/<int:location_id>', methods=['POST'])
def add_favorite_location(user_id, location_id):
    user = User.query.get(user_id)
    location = Location.query.get(location_id)

    if not user:
        abort(404, description="Usuario no encontrado")
    if not location:
        abort(404, description="Localización no encontrada")

    existing = FavoriteLocation.query.filter_by(user_id=user_id, location_id=location_id).first()
    if existing:
        abort(400, description="Esta localización ya está en favoritos")

    try:
        new_fav = FavoriteLocation(user_id=user_id, location_id=location_id)
        db.session.add(new_fav)
        db.session.commit()
        return jsonify(new_fav.serialize()), 201
    except Exception as e:
        db.session.rollback()
        abort(500, description=f"Error al añadir favorito: {str(e)}")

# 2. DELETE: Eliminar localización favorita
@app.route('/users/<int:user_id>/favorites/locations/<int:location_id>', methods=['DELETE'])
def delete_favorite_location(user_id, location_id):
    favorite = FavoriteLocation.query.filter_by(user_id=user_id, location_id=location_id).first()

    if not favorite:
        abort(404, description="Favorito no encontrado")

    try:
        db.session.delete(favorite)
        db.session.commit()
        return jsonify({"msg": "Localización eliminada de favoritos"}), 200
    except Exception as e:
        db.session.rollback()
        abort(500, description=f"Error al eliminar favorito: {str(e)}")


if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=PORT, debug=False)