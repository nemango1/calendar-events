# Запуск контейнеров
docker compose up -d --build

# прямая команда для создания таблицы
docker exec -it coursework-db-1 psql -U user -d calendar_db -c "
CREATE TABLE IF NOT EXISTS events (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    event_date TIMESTAMP NOT NULL,
    reminder_sent BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"

# Просмотр логов
docker compose logs web --tail=50

#запуск контейнера 
docker compose up -d

открыть 
http://localhost:5000
