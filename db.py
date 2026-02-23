import os
import psycopg2

def init_db():
    conn = psycopg2.connect(os.environ['DATABASE_URL'])
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS product_descriptions (
            id SERIAL PRIMARY KEY,
            product_name TEXT NOT NULL,
            description TEXT NOT NULL,
            created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
        );
    """)
    conn.commit()
    cur.close()
    conn.close()

if __name__ == '__main__':
    init_db()
