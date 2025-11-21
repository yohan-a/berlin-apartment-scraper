import os
from flask import Flask, jsonify
from db import get_db_connection

# Initialize the Flask app
app = Flask(__name__)

@app.route('/')
def hello_world():
    return 'Hello! Your Berlin Apartment API is running. Try /apartments'

@app.route('/apartments', methods=['GET'])
def get_apartments():
    # 1. Get a database connection and cursor
    conn = get_db_connection()
    cur = conn.cursor()

    # 2. Execute a query to get all apartments
    cur.execute('SELECT title, price, size, address, url, scraped_at FROM apartments;')

    # 3. Fetch all the results
    apartments_raw = cur.fetchall()

    # 4. Convert the list of tuples into a list of dictionaries.
    columns = [desc[0] for desc in cur.description]
    apartments_list = [dict(zip(columns, row)) for row in apartments_raw]

    # 5. Close the cursor and connection
    cur.close()
    conn.close()

    # 6. Return the list as JSON
    return jsonify(apartments_list)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=int(os.getenv('PORT', 5000)))