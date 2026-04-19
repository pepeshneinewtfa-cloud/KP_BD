# forms.py
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, IntegerField, DateField, SelectField, SubmitField, DecimalField, TextAreaField
from wtforms.validators import DataRequired, Length, NumberRange, Optional

class LoginForm(FlaskForm):
    username = StringField('Логин', validators=[DataRequired(), Length(min=3, max=50)])
    password = PasswordField('Пароль', validators=[DataRequired(), Length(min=3, max=100)])
    submit = SubmitField('Войти')

class PlayerForm(FlaskForm):
    name = StringField('Имя игрока', validators=[DataRequired(), Length(min=2, max=100)])
    position = StringField('Позиция', validators=[Length(max=50)])
    coach_id = SelectField('Тренер', coerce=int, validators=[Optional()])
    salary = DecimalField('Зарплата', validators=[NumberRange(min=0)])
    goal_bonus = DecimalField('Бонус за гол', validators=[NumberRange(min=0)])
    status = SelectField('Статус', choices=[('Здоров', 'Здоров'), ('Травмирован', 'Травмирован'), ('Уволен', 'Уволен')], validators=[DataRequired()])
    submit = SubmitField('Сохранить')

class CoachForm(FlaskForm):
    name = StringField('Имя тренера', validators=[DataRequired(), Length(min=2, max=100)])
    role = StringField('Роль', validators=[DataRequired(), Length(max=50)])
    salary = DecimalField('Зарплата', validators=[NumberRange(min=0)])
    submit = SubmitField('Сохранить')

class MatchForm(FlaskForm):
    date = DateField('Дата матча', validators=[DataRequired()])
    opponent = StringField('Соперник', validators=[DataRequired(), Length(min=2, max=100)])
    home_score = IntegerField('Голов дома', validators=[NumberRange(min=0)])
    away_score = IntegerField('Голов гостей', validators=[NumberRange(min=0)])
    stadium_id = SelectField('Стадион', coerce=int, validators=[Optional()])
    attendance = IntegerField('Болельщиков', validators=[NumberRange(min=0)])
    submit = SubmitField('Сохранить')

class StatForm(FlaskForm):
    player_id = SelectField('Игрок', coerce=int, validators=[DataRequired()])
    goals = IntegerField('Голы', validators=[NumberRange(min=0)])
    assists = IntegerField('Передачи', validators=[NumberRange(min=0)])
    yellow_cards = IntegerField('Жёлтые карточки', validators=[NumberRange(min=0)])
    red_cards = IntegerField('Красные карточки', validators=[NumberRange(min=0)])
    card_minutes = TextAreaField('Карточки (минуты и типы, JSON)', description='Пример: [{"min": 23, "type": "yellow"}, {"min": 67, "type": "red"}]')
    submit = SubmitField('Добавить')