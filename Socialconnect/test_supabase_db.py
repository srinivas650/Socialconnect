import psycopg2

try:
    conn = psycopg2.connect(
        dbname="postgres",
        user="postgres",
        password="Srinivas@6874570%",
        host="postgres.hdutvhypbqbsncjhvdyp",
        port="5432",
        sslmode="require"
    )
    print("✅ Connection successful!")
    conn.close()
except Exception as e:
    print("❌ Connection failed:", e)
