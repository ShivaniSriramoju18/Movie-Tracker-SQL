import pyodbc

conn = pyodbc.connect(
  "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=.\\SQLEXPRESS;"
    "DATABASE=MovieTracker;"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)
cursor = conn.cursor()

# ── 1. CREATE TABLES ──────────────────────────────────────
cursor.execute("""
IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='genres' AND xtype='U')
CREATE TABLE genres (
    id    INT IDENTITY(1,1) PRIMARY KEY,
    name  NVARCHAR(50) NOT NULL UNIQUE
)
""")

cursor.execute("""
IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='movies' AND xtype='U')
CREATE TABLE movies (
    id            INT IDENTITY(1,1) PRIMARY KEY,
    title         NVARCHAR(100) NOT NULL,
    genre_id      INT FOREIGN KEY REFERENCES genres(id),
    release_year  INT,
    rating        DECIMAL(3,1) CHECK(rating BETWEEN 1 AND 10),
    status        NVARCHAR(20) CHECK(status IN ('watched','want_to_watch','dropped')),
    added_on      DATE DEFAULT CAST(GETDATE() AS DATE)
)
""")
conn.commit()

# ── 2. INSERT DATA ────────────────────────────────────────
cursor.execute("IF NOT EXISTS (SELECT 1 FROM genres) BEGIN INSERT INTO genres(name) VALUES ('Action'),('Thriller'),('Sci-Fi'),('Drama') END")

cursor.execute("""
IF NOT EXISTS (SELECT 1 FROM movies)
INSERT INTO movies (title, genre_id, release_year, rating, status) VALUES
('Inception',       3, 2010, 9.2, 'watched'),
('The Dark Knight', 2, 2008, 9.5, 'watched'),
('Interstellar',    3, 2014, 8.8, 'watched'),
('Parasite',        4, 2019, 9.0, 'watched'),
('Dune',            3, 2021, 8.5, 'want_to_watch'),
('Oppenheimer',     4, 2023, 8.9, 'want_to_watch')
""")
conn.commit()

# ── 3. QUERIES ────────────────────────────────────────────

print("\n📽️ All watched movies, highest rated first:")
cursor.execute("""
    SELECT m.title, g.name AS genre, m.release_year, m.rating
    FROM movies m
    JOIN genres g ON m.genre_id = g.id
    WHERE m.status = 'watched'
    ORDER BY m.rating DESC
""")
for row in cursor.fetchall():
    print(row)

print("\n⭐ Average rating per genre:")
cursor.execute("""
    SELECT g.name, ROUND(AVG(m.rating), 2) AS avg_rating, COUNT(*) AS total
    FROM movies m
    JOIN genres g ON m.genre_id = g.id
    WHERE m.status = 'watched'
    GROUP BY g.name
    ORDER BY avg_rating DESC
""")
for row in cursor.fetchall():
    print(row)

print("\n🎯 My Watchlist:")
cursor.execute("""
    SELECT title, release_year FROM movies
    WHERE status = 'want_to_watch'
    ORDER BY release_year DESC
""")
for row in cursor.fetchall():
    print(row)

conn.close()

