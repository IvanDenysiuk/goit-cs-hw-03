from faker import Faker
import psycopg2
import random

fake = Faker()

# Підключення до бази
conn = psycopg2.connect(
    dbname="task_db",
    user="postgres",
    password="your_password",
    host="localhost",
    port="5432"
)
cur = conn.cursor()

# Додаємо статуси
statuses = ['new', 'in progress', 'completed']
for status in statuses:
    cur.execute("INSERT INTO status (name) VALUES (%s) ON CONFLICT DO NOTHING;", (status,))

# Додаємо користувачів
for _ in range(10):
    fullname = fake.name()
    email = fake.unique.email()
    cur.execute("INSERT INTO users (fullname, email) VALUES (%s, %s);", (fullname, email))

# Отримуємо ID користувачів і статусів
cur.execute("SELECT id FROM users;")
user_ids = [row[0] for row in cur.fetchall()]
cur.execute("SELECT id FROM status;")
status_ids = [row[0] for row in cur.fetchall()]

# Додаємо завдання
for _ in range(30):
    title = fake.sentence(nb_words=4)
    description = fake.paragraph(nb_sentences=3)
    status_id = random.choice(status_ids)
    user_id = random.choice(user_ids)
    cur.execute("""
        INSERT INTO tasks (title, description, status_id, user_id)
        VALUES (%s, %s, %s, %s);
    """, (title, description, status_id, user_id))

conn.commit()
cur.close()
conn.close()
print("Дані успішно вставлені!")