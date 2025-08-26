from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from config import app, db
from werkzeug.security import generate_password_hash, check_password_hash

from models import *
from formulario import EventForm, RegisterForm, LoginForm

"""
pip install flask, flask-wtf
flask_sqlalchemy, flask_login

"""


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    formulario = RegisterForm()

    if formulario.validate_on_submit():
        usu = formulario.username.data
        sen = formulario.password.data
        
        usu_ex = User.query.filter_by(username=usu).first()

        if usu_ex:
            flash('Usuário já existe')
        else:
            # Hash the password before storing
            hashed_password = generate_password_hash(sen, method='pbkdf2:sha256')
            novo_usuario = User(username=usu, password=hashed_password)
            db.session.add(novo_usuario)
            db.session.commit()
            flash('Usuário criado com sucesso!')
            return redirect(url_for('login'))

    return render_template('register.html', form=formulario)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
        
    formulario = LoginForm()
    
    if formulario.validate_on_submit():
        username = formulario.username.data
        password = formulario.password.data
        
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password, password):
            login_user(user)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('dashboard'))
        else:
            flash('Login falhou. Verifique seu usuário e senha.')
    
    return render_template('login.html', form=formulario)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))


@app.route('/dashboard')
@login_required
def dashboard():
    # Get all events
    todos_eventos = Evento.query.all()
    
    # Get current user's events
    meus_eventos = Evento.query.filter_by(id_usuario=current_user.id).all()
    
    return render_template('dashboard.html', 
                           todos_eventos=todos_eventos, 
                           meus_eventos=meus_eventos)


@app.route('/create_event', methods=['GET', 'POST'])
@login_required
def create_event():

    formulario = EventForm()

    if formulario.validate_on_submit():
        nome = formulario.event_name.data
        desc = formulario.description.data
        dat = formulario.event_date.data

        novoEvento = Evento(nome=nome, descricao=desc, dataEvento=dat, id_usuario=current_user.id)
        db.session.add(novoEvento)
        db.session.commit()

        print('-'*10)
        print(f'> {nome}')
        print(f'> {desc}')
        print(f'> {dat}')
        print('-'*10)

        return redirect(url_for('dashboard'))

    return render_template('create_event.html', form=formulario)


@app.route('/edit_event/<int:event_id>', methods=['GET', 'POST'])
@login_required
def edit_event(event_id):
    # Get the event
    evento = Evento.query.get_or_404(event_id)
    
    # Check if the current user owns this event
    if evento.id_usuario != current_user.id:
        flash('Você não tem permissão para editar este evento.')
        return redirect(url_for('dashboard'))
    
    # Create form with event data
    form = EventForm()
    
    if request.method == 'GET':
        # Pre-fill the form with existing data
        form.event_name.data = evento.nome
        form.event_date.data = evento.dataEvento
        form.description.data = evento.descricao
    
    if form.validate_on_submit():
        # Update event with new data
        evento.nome = form.event_name.data
        evento.dataEvento = form.event_date.data
        evento.descricao = form.description.data
        
        db.session.commit()
        flash('Evento atualizado com sucesso!')
        return redirect(url_for('dashboard'))
    
    return render_template('edit_event.html', form=form)


@app.route('/delete_event/<int:event_id>', methods=['POST'])
@login_required
def delete_event(event_id):
    evento = Evento.query.get_or_404(event_id)
    
    # Check if the current user owns this event
    if evento.id_usuario != current_user.id:
        flash('Você não tem permissão para excluir este evento.')
        return redirect(url_for('dashboard'))
    
    db.session.delete(evento)
    db.session.commit()
    flash('Evento excluído com sucesso!')
    
    return redirect(url_for('dashboard'))


if __name__ == '__main__':
    app.run(debug=True)
