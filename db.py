import os
import mysql.connector
from dotenv import load_dotenv
from urllib.parse import urlparse

# Load environment variables from .env file
load_dotenv()

# Get the database URL from the environment
DATABASE_URL = os.getenv('DATABASE_URL')

if not DATABASE_URL:
    raise ValueError("No DATABASE_URL set in the .env file")

# Parse the DATABASE_URL to get connection details
# MySQL URL format: mysql://user:password@host:port/database
try:
    result = urlparse(DATABASE_URL)
    db_config = {
        'user': result.username,
        'password': result.password,
        'host': result.hostname,
        'port': result.port or 3306,
        'database': result.path[1:] # Remove the leading '/'
    }
except Exception as e:
    print(f"Error parsing DATABASE_URL: {e}")
    raise

def get_db_connection():
    """
    Creates and returns a new MySQL database connection.
    """
    try:
        conn = mysql.connector.connect(**db_config)
        return conn
    except mysql.connector.Error as e:
        print(f"Error connecting to MySQL database: {e}")
        print("Please check your DATABASE_URL, credentials, and if the MySQL server is running.")
        raise