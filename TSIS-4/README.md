# TSIS 4 — Snake
Based on Practice 11: weighted food, 5-second food expiration, score-based levels and speed formula retained.

## macOS setup
Install and start PostgreSQL if not already installed:
```sh
brew install postgresql@16
brew services start postgresql@16
export PATH="$(brew --prefix postgresql@16)/bin:$PATH"
createdb snake_game
python3 -m pip install -r requirements.txt
python3 main.py
```
If the database already exists, skip createdb. Default connection uses your local PostgreSQL user. For another server set DATABASE_URL in your terminal (do not commit credentials). Tables are created automatically on Play or Leaderboard.

Type username, click Play, use arrow keys. Escape returns to menu. Dark red = poison; orange = boost; purple = slow; cyan = shield; gray = obstacles. Shield redirects to a legal adjacent cell on wall/self collision; obstacles remain fatal. Settings RGB sliders accept any integer RGB value. Results are saved on game over, not on quitting a run.

Git: create an empty TSIS4 repository, then git init, git add ., git commit -m "Add PostgreSQL leaderboard and advanced Snake gameplay", git branch -M main, git remote add origin YOUR_REPO_URL, git push -u origin main.
