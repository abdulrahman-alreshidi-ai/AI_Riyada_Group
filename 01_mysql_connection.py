import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

connection = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME")
)

if connection.is_connected():
    print("Connected to MySQL successfully!")
cursor = connection.cursor()

cursor.execute("SELECT COUNT(*) FROM customers")

result = cursor.fetchone()

print("Total customers:", result[0])
cursor.close()
connection.close()