# models.py
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)

class Stadium(db.Model):
    __tablename__ = 'stadiums'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    capacity = db.Column(db.Integer, default=0)

class Coach(db.Model):
    __tablename__ = 'coaches'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    salary = db.Column(db.Numeric(10, 2), default=0.00)
    role = db.Column(db.String(50), default='Head Coach')

class Player(db.Model):
    __tablename__ = 'players'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    position = db.Column(db.String(50))
    coach_id = db.Column(db.Integer, db.ForeignKey('coaches.id', ondelete='SET NULL'))
    total_goals = db.Column(db.Integer, default=0)
    salary = db.Column(db.Numeric(10, 2), default=0.00)
    goal_bonus = db.Column(db.Numeric(10, 2), default=0.00)
    status = db.Column(db.Enum('Здоров', 'Травмирован', 'Уволен'), default='Здоров')

class Match(db.Model):
    __tablename__ = 'matches'
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    opponent = db.Column(db.String(100), nullable=False)
    home_score = db.Column(db.Integer, default=0)
    away_score = db.Column(db.Integer, default=0)
    stadium_id = db.Column(db.Integer, db.ForeignKey('stadiums.id', ondelete='SET NULL'))
    attendance = db.Column(db.Integer, default=0)

class PlayerStat(db.Model):
    __tablename__ = 'player_stats'
    id = db.Column(db.Integer, primary_key=True)
    player_id = db.Column(db.Integer, db.ForeignKey('players.id', ondelete='CASCADE'), nullable=False)
    match_id = db.Column(db.Integer, db.ForeignKey('matches.id', ondelete='CASCADE'), nullable=False)
    goals = db.Column(db.Integer, default=0)
    assists = db.Column(db.Integer, default=0)
    yellow_cards = db.Column(db.Integer, default=0)
    red_cards = db.Column(db.Integer, default=0)
    card_minutes = db.Column(db.JSON)
    __table_args__ = (db.UniqueConstraint('player_id', 'match_id', name='_player_match_uc'),)