# app.py
import json
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import text
from models import db, User, Player, Coach, Match, PlayerStat, Stadium
from forms import LoginForm, PlayerForm, CoachForm, MatchForm, StatForm

app = Flask(__name__)
app.config['SECRET_KEY'] = 'supersecretkey-for-demo-only-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://root:1234@localhost/football_club?charset=utf8mb4'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['WTF_CSRF_ENABLED'] = True  # Включено по умолчанию

db.init_app(app)
login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        username = form.username.data
        password = form.password.data
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Неверное имя пользователя или пароль', 'error')
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    top_scorers = db.session.execute(text("SELECT * FROM top_scorers")).fetchall()
    match_results = db.session.execute(text("SELECT * FROM match_results ORDER BY date DESC LIMIT 5")).fetchall()
    coach_info = db.session.execute(text("SELECT * FROM coach_team_info")).fetchall()
    return render_template('dashboard.html', top_scorers=top_scorers, match_results=match_results, coach_info=coach_info)

# === Игроки ===
@app.route('/players')
@login_required
def players():
    players = Player.query.all()
    coaches = Coach.query.all()
    return render_template('players.html', players=players, coaches=coaches)

@app.route('/player/add', methods=['GET', 'POST'])
@login_required
def add_player():
    form = PlayerForm()
    coaches = Coach.query.all()
    form.coach_id.choices = [(0, "— Без тренера —")] + [(c.id, c.name) for c in coaches]
    if form.validate_on_submit():
        try:
            coach_id = form.coach_id.data or None
            if coach_id == 0:
                coach_id = None
            
            salary = float(form.salary.data) if form.salary.data and str(form.salary.data).strip() else 0.0
            goal_bonus = float(form.goal_bonus.data) if form.goal_bonus.data and str(form.goal_bonus.data).strip() else 0.0
            
            new_player = Player(
                name=form.name.data,
                position=form.position.data,
                coach_id=coach_id,
                salary=salary,
                goal_bonus=goal_bonus,
                status=form.status.data
            )
            db.session.add(new_player)
            db.session.commit()
            flash('Игрок добавлен!', 'success')
            return redirect(url_for('players'))
        except Exception as e:
            db.session.rollback()
            flash(f'Ошибка при добавлении: {str(e)}', 'error')
    return render_template('player_form.html', form=form, edit=False)

@app.route('/player/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_player(id):
    player = Player.query.get_or_404(id)
    form = PlayerForm(obj=player)
    coaches = Coach.query.all()
    form.coach_id.choices = [(0, "— Без тренера —")] + [(c.id, c.name) for c in coaches]
    if player.coach_id:
        form.coach_id.data = player.coach_id
    else:
        form.coach_id.data = 0

    if form.validate_on_submit():
        try:
            coach_id = form.coach_id.data
            player.coach_id = None if coach_id == 0 else coach_id
            player.name = form.name.data
            player.position = form.position.data
            player.salary = float(form.salary.data) if form.salary.data and str(form.salary.data).strip() else 0.0
            player.goal_bonus = float(form.goal_bonus.data) if form.goal_bonus.data and str(form.goal_bonus.data).strip() else 0.0
            player.status = form.status.data
            db.session.commit()
            flash('Игрок обновлён!', 'success')
            return redirect(url_for('players'))
        except Exception as e:
            db.session.rollback()
            flash(f'Ошибка при обновлении: {str(e)}', 'error')
    return render_template('player_form.html', form=form, edit=True, player=player)

@app.route('/player/delete/<int:id>')
@login_required
def delete_player(id):
    player = Player.query.get_or_404(id)
    db.session.delete(player)
    db.session.commit()
    flash('Игрок удалён!', 'success')
    return redirect(url_for('players'))

# === Тренеры ===
@app.route('/coaches')
@login_required
def coaches():
    coaches = Coach.query.all()
    return render_template('coaches.html', coaches=coaches)

@app.route('/coach/add', methods=['GET', 'POST'])
@login_required
def add_coach():
    form = CoachForm()
    if form.validate_on_submit():
        try:
            coach = Coach(
                name=form.name.data,
                role=form.role.data,
                salary=float(form.salary.data) if form.salary.data and str(form.salary.data).strip() else 0.0
            )
            db.session.add(coach)
            db.session.commit()
            flash('Тренер добавлен!', 'success')
            return redirect(url_for('coaches'))
        except Exception as e:
            db.session.rollback()
            flash(f'Ошибка при добавлении: {str(e)}', 'error')
    return render_template('coach_form.html', form=form, edit=False)

@app.route('/coach/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_coach(id):
    coach = Coach.query.get_or_404(id)
    form = CoachForm(obj=coach)
    if form.validate_on_submit():
        try:
            coach.name = form.name.data
            coach.role = form.role.data
            coach.salary = float(form.salary.data) if form.salary.data and str(form.salary.data).strip() else 0.0
            db.session.commit()
            flash('Тренер обновлён!', 'success')
            return redirect(url_for('coaches'))
        except Exception as e:
            db.session.rollback()
            flash(f'Ошибка при обновлении: {str(e)}', 'error')
    return render_template('coach_form.html', form=form, edit=True)

@app.route('/coach/delete/<int:id>')
@login_required
def delete_coach(id):
    coach = Coach.query.get_or_404(id)
    db.session.delete(coach)
    db.session.commit()
    flash('Тренер удалён!', 'success')
    return redirect(url_for('coaches'))

# === Матчи ===
@app.route('/matches')
@login_required
def matches():
    matches = Match.query.order_by(Match.date.desc()).all()
    stadiums = Stadium.query.all()
    return render_template('matches.html', matches=matches, stadiums=stadiums)

@app.route('/match/add', methods=['GET', 'POST'])
@login_required
def add_match():
    form = MatchForm()
    stadiums = Stadium.query.all()
    form.stadium_id.choices = [(0, "— Без стадиона —")] + [(s.id, s.name) for s in stadiums]
    if form.validate_on_submit():
        try:
            stadium_id = form.stadium_id.data or None
            if stadium_id == 0:
                stadium_id = None
            new_match = Match(
                date=form.date.data,
                opponent=form.opponent.data,
                home_score=form.home_score.data,
                away_score=form.away_score.data,
                stadium_id=stadium_id,
                attendance=form.attendance.data
            )
            db.session.add(new_match)
            db.session.commit()
            flash('Матч добавлен!', 'success')
            return redirect(url_for('matches'))
        except Exception as e:
            db.session.rollback()
            flash(f'Ошибка при добавлении: {str(e)}', 'error')
    return render_template('match_form.html', form=form, edit=False)

@app.route('/match/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_match(id):
    match = Match.query.get_or_404(id)
    form = MatchForm(obj=match)
    stadiums = Stadium.query.all()
    form.stadium_id.choices = [(0, "— Без стадиона —")] + [(s.id, s.name) for s in stadiums]
    if match.stadium_id:
        form.stadium_id.data = match.stadium_id
    else:
        form.stadium_id.data = 0

    if form.validate_on_submit():
        try:
            stadium_id = form.stadium_id.data
            match.stadium_id = None if stadium_id == 0 else stadium_id
            match.date = form.date.data
            match.opponent = form.opponent.data
            match.home_score = form.home_score.data
            match.away_score = form.away_score.data
            match.attendance = form.attendance.data
            db.session.commit()
            flash('Матч обновлён!', 'success')
            return redirect(url_for('matches'))
        except Exception as e:
            db.session.rollback()
            flash(f'Ошибка при обновлении: {str(e)}', 'error')
    return render_template('match_form.html', form=form, edit=True, match=match)

@app.route('/match/delete/<int:id>')
@login_required
def delete_match(id):
    match = Match.query.get_or_404(id)
    db.session.delete(match)
    db.session.commit()
    flash('Матч удалён!', 'success')
    return redirect(url_for('matches'))

# === Статистика ===
@app.route('/stats/<int:match_id>')
@login_required
def stats(match_id):
    match = Match.query.get_or_404(match_id)
    stats = PlayerStat.query.filter_by(match_id=match_id).all()
    players = Player.query.all()
    form = StatForm()
    form.player_id.choices = [(p.id, p.name) for p in players]
    return render_template('stats.html', match=match, stats=stats, players=players, form=form)

@app.route('/stat/add/<int:match_id>', methods=['POST'])
@login_required
def add_stat(match_id):
    form = StatForm()
    players = Player.query.all()
    form.player_id.choices = [(p.id, p.name) for p in players]
    if form.validate_on_submit():
        existing = PlayerStat.query.filter_by(player_id=form.player_id.data, match_id=match_id).first()
        if existing:
            flash('Статистика для этого игрока уже существует!', 'error')
        else:
            try:
                card_minutes = json.loads(form.card_minutes.data) if form.card_minutes.data.strip() else []
            except Exception as e:
                card_minutes = []
                flash(f'Ошибка в JSON карточек: {e}', 'error')
            stat = PlayerStat(
                player_id=form.player_id.data,
                match_id=match_id,
                goals=form.goals.data,
                assists=form.assists.data,
                yellow_cards=form.yellow_cards.data,
                red_cards=form.red_cards.data,
                card_minutes=card_minutes
            )
            db.session.add(stat)
            db.session.commit()
            flash('Статистика добавлена!', 'success')
    else:
        for field, errors in form.errors.items():
            for error in errors:
                flash(f"Ошибка в {field}: {error}", 'error')
    return redirect(url_for('stats', match_id=match_id))

# === Зарплаты ===
@app.route('/salaries')
@login_required
def salaries():
    salaries = db.session.execute(text("SELECT * FROM all_salaries")).fetchall()
    return render_template('salaries.html', salaries=salaries)

# === Инициализация ===
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        if not User.query.filter_by(username='admin').first():
            admin = User(
                username='admin',
                password=generate_password_hash('admin', method='pbkdf2:sha256')
            )
            db.session.add(admin)
            db.session.commit()
    app.run(debug=True)