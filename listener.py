import os
import psycopg2
import smtplib
from email.mime.text import MIMEText

# --- Database connection from environment variables ---
conn = psycopg2.connect(
    dbname=os.environ["DB_NAME"],
    user=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"],
    host=os.environ["DB_HOST"],
    port="5432"
)
conn.set_isolation_level(psycopg2.extensions.ISOLATION_LEVEL_AUTOCOMMIT)
cur = conn.cursor()

# --- Listen to PostgreSQL channel ---
cur.execute("LISTEN new_insert_channel;")
print("🎧 Listening for new inserts...")

# --- Email setup ---
EMAIL_FROM = os.environ["EMAIL_FROM"]
EMAIL_TO = os.environ["EMAIL_TO"]
EMAIL_PASSWORD = os.environ["EMAIL_PASSWORD"]

while True:
    conn.poll()
    while conn.notifies:
        notify = conn.notifies.pop(0)
        new_data = notify.payload

        msg = MIMEText(f"New row inserted:\n\n{new_data}")
        msg["Subject"] = "🔔 New Database Entry Notification"
        msg["From"] = EMAIL_FROM
        msg["To"] = EMAIL_TO

        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(EMAIL_FROM, EMAIL_PASSWORD)
            server.send_message(msg)
            print(f"📩 Email sent to {EMAIL_TO}")
