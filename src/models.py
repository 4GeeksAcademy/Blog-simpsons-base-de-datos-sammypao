from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, ForeignKey, DateTime
from sqlalchemy.sql import func
import datetime
from typing import List

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'user'

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(80), nullable=False)
    first_name: Mapped[str] = mapped_column(String(50), nullable=False)
    last_name: Mapped[str] = mapped_column(String(50), nullable=False)
    subscription_date: Mapped[datetime.datetime] = mapped_column(DateTime, server_default=func.now())


    favorite_characters: Mapped[List["FavoriteCharacter"]] = relationship(
        back_populates="user", cascade="all, delete-orphan")
    
    favorite_locations: Mapped[List["FavoriteLocation"]] = relationship(
        back_populates="user", cascade="all, delete-orphan")
    
    favorite_episodes: Mapped[List["FavoriteEpisode"]] = relationship(
        back_populates="user", cascade="all, delete-orphan")
    

    def serialize(self):
        return {
            "id": self.id,
            "email": self.email,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "subscription_date": self.subscription_date,
        }
    

# --- LOS PERSONAJES ---
class Character(db.Model):
    __tablename__ = 'character'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(String(250))
    

    favorited_by: Mapped[List["FavoriteCharacter"]] = relationship(
        back_populates="character")
    

    def serialize(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description
        }
    
# --- LA TABLA DE ME GUSTA (Personaje) ---
class FavoriteCharacter(db.Model):
    __tablename__ = 'favorite_character'

    id: Mapped[int] = mapped_column(primary_key=True)
    
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id", ondelete="CASCADE"))
    character_id: Mapped[int] = mapped_column(ForeignKey("character.id", ondelete="CASCADE"))


    user: Mapped["User"] = relationship(
        back_populates="favorite_characters")
    
    character: Mapped["Character"] = relationship(
        back_populates="favorited_by")
    

    def serialize(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "character_id": self.character_id
        }
    

# --- EL LUGAR ---
class Location(db.Model):
    __tablename__ = 'location'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    type: Mapped[str] = mapped_column(String(50)) # Bar, Casa, Escuela...
    address: Mapped[str] = mapped_column(String(200))

    # Relación inversa para saber quién le dio like (opcional)
    favorited_by: Mapped[List["FavoriteLocation"]] = relationship(back_populates="location")

    def serialize(self):
        return {
            "id": self.id,
            "name": self.name,
            "type": self.type,
            "address": self.address
        }

# --- LA TABLA DE ME GUSTA (Lugar) ---
class FavoriteLocation(db.Model):
    __tablename__ = 'favorite_location'

    id: Mapped[int] = mapped_column(primary_key=True)
    
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id", ondelete="CASCADE"))
    
    location_id: Mapped[int] = mapped_column(ForeignKey("location.id", ondelete="CASCADE"))

    user: Mapped["User"] = relationship(
        back_populates="favorite_locations")
    
    location: Mapped["Location"] = relationship(
        back_populates="favorited_by")


    def serialize(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "location_id": self.location_id
        }
    
# --- EL EPISODIO ---
class Episode(db.Model):
    __tablename__ = 'episode'

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    release_date: Mapped[str] = mapped_column(String(50)) # Fecha de emisión
    director: Mapped[str] = mapped_column(String(100))

    favorited_by: Mapped[List["FavoriteEpisode"]] = relationship(back_populates="episode")

    def serialize(self):
        return {
            "id": self.id,
            "title": self.title,
            "release_date": self.release_date
        }
    

# --- LA TABLA DE ME GUSTA (Episodio) ---
class FavoriteEpisode(db.Model):
    __tablename__ = 'favorite_episode'

    id: Mapped[int] = mapped_column(primary_key=True)
    

    user_id: Mapped[int] = mapped_column(ForeignKey("user.id", ondelete="CASCADE"))
    episode_id: Mapped[int] = mapped_column(ForeignKey("episode.id", ondelete="CASCADE"))


    user: Mapped["User"] = relationship(
        back_populates="favorite_episodes")
    
    episode: Mapped["Episode"] = relationship(
        back_populates="favorited_by")
    

    def serialize(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "episode_id": self.episode_id
        }
