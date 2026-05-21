from celery import Celery
import os


celery = Celery(
    'tasks',
    broker=os.getenv('REDIS_URL', 'redis://redis:6379/0'),
    backend=os.getenv('REDIS_URL', 'redis://redis:6379/0')
)

celery.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    broker_connection_retry_on_startup=True
)

@celery.task
def send_reminder(event_id):
    from app import db, create_app
    from app.models import Event
    
    app = create_app()
    with app.app_context():
        try:
            event = db.session.get(Event, event_id)
            if event and not event.reminder_sent:
                import logging
                logging.info(f"🔔 НАПОМИНАНИЕ: Событие '{event.title}' на {event.event_date}")
                event.reminder_sent = True
                db.session.commit()
                return True
        except Exception as e:
            import logging
            logging.error(f"Ошибка: {e}")
    return False

@celery.task
def check_upcoming_events():
    from app import db, create_app
    from app.models import Event
    from datetime import datetime, timedelta
    import logging
    
    app = create_app()
    with app.app_context():
        try:
            now = datetime.utcnow()
            logging.info(f"Проверка событий в {now}")
            
            upcoming = Event.query.filter(
                Event.event_date <= now + timedelta(minutes=1),
                Event.event_date > now,
                Event.reminder_sent == False
            ).all()
            
            logging.info(f"Найдено событий: {len(upcoming)}")
            
            for event in upcoming:
                logging.info(f"Напоминание для: {event.title}")
                send_reminder.delay(event.id)
            
            return f"Проверено {len(upcoming)} событий"
        except Exception as e:
            logging.error(f"Ошибка: {e}")
            return f"Ошибка: {e}"

# Периодическая задача
@celery.on_after_configure.connect
def setup_periodic_tasks(sender, **kwargs):
    sender.add_periodic_task(60.0, check_upcoming_events.s(), name='check events every minute')