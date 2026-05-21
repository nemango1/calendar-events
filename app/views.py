from flask import Blueprint, render_template, redirect, url_for, flash, request
from app import db
from app.models import Event
from datetime import datetime, timedelta

main = Blueprint('main', __name__)

@main.route('/')
def index():
    events = Event.query.order_by(Event.event_date).all()
    
    
    for event in events:
        event.msk_date = event.event_date + timedelta(hours=3)
    
    return render_template('index.html', events=events)

@main.route('/add', methods=['GET', 'POST'])
def add_event():
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        event_date_str = request.form.get('event_date')
        
        if title and event_date_str:
            try:
                event_date_str = event_date_str.replace('T', ' ')
                msk_time = datetime.strptime(event_date_str, '%Y-%m-%d %H:%M')
                event_date = msk_time - timedelta(hours=3)
                
                event = Event(
                    title=title,
                    description=description,
                    event_date=event_date
                )
                db.session.add(event)
                db.session.commit()
                flash('Событие успешно добавлено!', 'success')
                return redirect(url_for('main.calendar'))  
            except ValueError as e:
                flash(f'Неверный формат даты. Используйте ГГГГ-ММ-ДД ЧЧ:ММ', 'danger')
        else:
            flash('Заполните все обязательные поля', 'danger')
    
    return render_template('add_event.html')

@main.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_event(id):
    event = Event.query.get_or_404(id)
    
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        event_date_str = request.form.get('event_date')
        
        if title and event_date_str:
            try:
                event_date_str = event_date_str.replace('T', ' ')
                msk_time = datetime.strptime(event_date_str, '%Y-%m-%d %H:%M')
                event_date = msk_time - timedelta(hours=3)
                event.title = title
                event.description = description
                event.event_date = event_date
                db.session.commit()
                flash('Событие обновлено!', 'success')
                return redirect(url_for('main.calendar'))  
            except ValueError as e:
                flash(f'Неверный формат даты', 'danger')
        else:
            flash('Заполните все обязательные поля', 'danger')
    
    event.msk_date = event.event_date + timedelta(hours=3)
    return render_template('edit_event.html', event=event, timedelta=timedelta)

@main.route('/delete/<int:id>')
def delete_event(id):
    event = Event.query.get_or_404(id)
    db.session.delete(event)
    db.session.commit()
    flash('Событие удалено', 'success')
    return redirect(url_for('main.calendar'))  

@main.route('/calendar')
def calendar():
    events = Event.query.order_by(Event.event_date).all()
    for event in events:
        event.msk_date = event.event_date + timedelta(hours=3)
    return render_template('calendar.html', events=events)

@main.route('/check-notifications')
def check_notifications():
    """API для получения новых напоминаний"""
    try:
        now = datetime.utcnow()
        print(f"DEBUG: Текущее UTC время: {now}")
        
        # Убираем фильтр по времени, оставляем только reminder_sent == False
        reminders = Event.query.filter(
            Event.reminder_sent == False
        ).all()
        
        print(f"DEBUG: Найдено неотправленных событий: {len(reminders)}")
        
        result = []
        for event in reminders:
            # Отмечаем как отправленные
            event.reminder_sent = True
            msk_time = event.event_date + timedelta(hours=3)
            result.append({
                'id': event.id,
                'title': event.title,
                'message': f'Событие на {msk_time.strftime("%Y-%m-%d %H:%M")} МСК\n{event.description or "Нет описания"}'
            })
        
        if result:
            db.session.commit()
            print(f"DEBUG: Отправлено {len(result)} напоминаний")
        
        return {'reminders': result}
    except Exception as e:
        print(f"Ошибка: {e}")
        return {'reminders': [], 'error': str(e)}