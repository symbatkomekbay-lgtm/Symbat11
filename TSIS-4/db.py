import os
import psycopg2

SCHEMA = '''CREATE TABLE IF NOT EXISTS players (id SERIAL PRIMARY KEY, username VARCHAR(50) UNIQUE NOT NULL);
CREATE TABLE IF NOT EXISTS game_sessions (id SERIAL PRIMARY KEY, player_id INTEGER REFERENCES players(id), score INTEGER NOT NULL, level_reached INTEGER NOT NULL, played_at TIMESTAMP DEFAULT NOW());'''

def connect():
    return psycopg2.connect(os.getenv('DATABASE_URL', 'dbname=snake_game connect_timeout=3'))

def query(sql, args=(), fetch=False):
    conn = connect()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(sql,args)
                return cur.fetchall() if fetch else None
    finally:
        conn.close()

def init():
    query(SCHEMA)

def best(name):
    return query('SELECT COALESCE(MAX(score),0) FROM game_sessions JOIN players ON players.id=player_id WHERE username=%s',(name,),True)[0][0]

def save(name,score,level):
    query('WITH p AS (INSERT INTO players(username) VALUES (%s) ON CONFLICT(username) DO UPDATE SET username=EXCLUDED.username RETURNING id) INSERT INTO game_sessions(player_id,score,level_reached) SELECT id,%s,%s FROM p',(name,score,level))

def top():
    return query('SELECT username,score,level_reached,played_at FROM game_sessions JOIN players ON players.id=player_id ORDER BY score DESC, played_at ASC LIMIT 10',fetch=True)
