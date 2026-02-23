import os
from flask import Flask, request, jsonify
from openai import OpenAI
import psycopg2
from psycopg2.extras import RealDictCursor
from tenacity import retry, stop_after_attempt, wait_fixed

app = Flask(__name__)

# Database connection
def get_db_connection():
    conn = psycopg2.connect(os.environ['DATABASE_URL'])
    return conn

# Tenacity retry decorator
@retry(stop=stop_after_attempt(3), wait=wait_fixed(2))
def get_openai_client():
    return OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

client = get_openai_client()

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "ok"})

@app.route('/generate-description', methods=['POST'])
def generate_description():
    data = request.json
    product_name = data.get('product_name')
    product_features = data.get('product_features')

    if not product_name or not product_features:
        return jsonify({"error": "product_name and product_features are required"}), 400

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "system",
                    "content": "You are a marketing expert specialized in writing compelling product descriptions for e-commerce websites. Your descriptions should be enthusiastic, benefit-oriented, and easy to read. Use short paragraphs and bullet points. The target audience is general consumers. The tone should be persuasive and exciting. Output format is HTML."
                },
                {
                    "role": "user",
                    "content": f"Generate a product description for: {product_name}. Key features: {', '.join(product_features)}."
                }
            ],
            temperature=0.7,
            max_tokens=256,
        )
        description = response.choices[0].message.content.strip()

        # Save to database
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO product_descriptions (product_name, description) VALUES (%s, %s)",
                    (product_name, description))
        conn.commit()
        cur.close()
        conn.close()

        return jsonify({"description": description})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8080)))
