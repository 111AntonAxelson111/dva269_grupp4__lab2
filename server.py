"""
The MovieMind terminal client implements the "Web Client UI" from the component diagram as a command-line interface. It also implements the User & Account Service, the Movie Catalog Service, curator tools and the Internal Dashboard used by the analysts. Users and their data are in second.db, the movies in main.db (see shared.connect()).

Run setup.py first (it builds main.db), then:
    python server.py                      normal start
    python server.py --simulate-ai-delay  the AI strategy hangs, to show the trending fallback
"""
import hashlib
import hmac
import os
import sqlite3
import sys
import time

import evaluation
from embeddings import retrieve_movies, similar_to_movies
from recommend import build_engine, popular_movie_ids
from shared import Config, query, execute
c = Config()

current_user = current_role = None  # Logged-in user, None if nobody is logged in
engine = popularity = None          # Created in main()


# User & Account Service
def hash_password(password, salt=None):
    """Hashes a password with a random salt and PBKDF2-SHA256 so stored credentials are secure.
    Input: password (str), salt (bytes, None = make a new random salt).
    Output: str "salt$hash" in hex, stored in User.passwordHash."""
    salt = salt or os.urandom(16)
    return salt.hex() + "$" + hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000).hex()

def logged_in(role=None):
    """Checks that someone is logged in (with the given role) and says so if not.
    Input: role (str or None = any role). Output: bool."""
    if current_user is None or role not in (None, current_role):
        print(f"Log in as {role or 'a user'} first.")
        return False
    return True

def register_user():
    """Create account: stores a new viewer, curator or data analyst with a hashed password.
    Input: none (reads the details from the terminal). Output: None."""
    email = input("Email: ").strip().lower()
    password = input("Password: ")
    role = {"2": "curator", "3": "analyst"}.get(
        input("Account type, 1: viewer, 2: curator, 3: data analyst (enter = Viewer): ").strip(), "viewer")
    
    department = input("Department: ").strip() if role == "curator" else None
    employee_id = input("Employee id: ").strip() if role == "analyst" else None
    if "@" not in email or not password:
        print("Enter a valid email and a password.")
        return
    try:
        execute("""INSERT INTO User (userID, email, passwordHash, role, departmentName, employeeId)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (email, email, hash_password(password), role, department, employee_id))
        print(f"{role.capitalize()} An account has been created, you can now log in.")
    except sqlite3.IntegrityError:
        print("That email is already registered.")

def login_user():
    """Log in: checks the password against the stored hash. On a viewer's first visit they
    then pick favorite genres and films.
    Input: none (reads email and password from the terminal). Output: None."""
    global current_user, current_role
    email = input("Email: ").strip().lower()
    password = input("Password: ")
    row = query("SELECT userID, passwordHash, role FROM User WHERE email = ?", (email,))
    if not row or not hmac.compare_digest(
            hash_password(password, bytes.fromhex(row[0][1].split("$")[0])), row[0][1]):
        print("Wrong email or password.")
        return
    current_user, _, current_role = row[0]
    print(f"Logged in as {email} ({current_role})")
    if current_role == "viewer" and not query("SELECT 1 FROM FavoriteGenre WHERE userID = ?", (current_user,)):
        initial_preferences()

def initial_preferences():
    """Lets the viewer choose favorite genres and films (films are saved as 5-star ratings).
    Input: none (reads from the terminal). Output: None."""
    if not logged_in("viewer"):
        return
    print("Genres:", ", ".join(c.all_movielens_genres))
    chosen = [g.strip().lower() for g in input("Favorite genres (comma separated): ").split(",")]
    chosen = [g for g in dict.fromkeys(chosen) if g in c.all_movielens_genres]
    execute("DELETE FROM FavoriteGenre WHERE userID = ?", (current_user,))
    execute("INSERT INTO FavoriteGenre (userID, genreName) VALUES (?, ?)", [(current_user, g) for g in chosen], many=True)
    print("Saved genres:", ", ".join(chosen) or "none")
    for title in filter(None, (t.strip() for t in input("Favorite films (titles, comma separated, enter = skip): ").split(","))):
        found = most_popular(query("SELECT movieLensMovieID FROM MovieLensMovie WHERE title LIKE ?", (f"%{title}%",)))[:1]
        if found:
            execute("INSERT OR REPLACE INTO Rating (userID, movieLensMovieID, stars) VALUES (?, ?, 5)", (current_user, found[0]))
        print(f"  {title}: " + ("saved" if found else "not found"))


# Movie Catalog Service 
def most_popular(rows):
    """Sorts movie ids with the most rated first.
    Input: rows (list of (movie id,) tuples from a query). Output: list[int]."""
    return sorted((r[0] for r in rows), key=lambda m: popularity.get(m, len(popularity)))

def print_movies(ids):
    """Prints id, title, year and genres of each movie, in the given order.
    Input: ids (list[int]) movie ids. Output: None."""
    for mid in ids:
        title, year, genres = query("""
            SELECT title, releaseYear, (SELECT GROUP_CONCAT(genreName, ', ') FROM Genre WHERE movieLensMovieID = :m)
            FROM MovieLensMovie WHERE movieLensMovieID = :m""", {"m": mid})[0]
        print(f"  [{mid}] {title} ({year if year != c.if_no_year_in_movie_lens_title else '?'})  [{genres or ''}]")
    if not ids:
        print(" No movies found.")

def browse(ids):
    """Lists movies and lets the user open one by its id.
    Input: ids (list[int]) movie ids. Output: None."""
    print_movies(ids)
    mid = input("Enter movie id to open (Enter = Back): ").strip() if ids else ""
    if mid.isdigit():
        open_movie(int(mid))

def search_movies():
    """Search or browse the catalog by title or genre, most popular first (Enter = Most popular).
    If the movie is not in the catalog, the AI suggests similar movies.
    Input: none (reads the text from the terminal). Output: None."""
    text = input("Search title or genre (enter = most popular): ").strip()
    rows = query("""SELECT movieLensMovieID FROM MovieLensMovie WHERE title LIKE :t
                    UNION SELECT movieLensMovieID FROM Genre WHERE genreName = LOWER(:g)""",
                 {"t": f"%{text}%", "g": text})
    if rows:
        return browse(most_popular(rows)[:20])
    print(f'"{text}" is not in the catalog. Similar movies:')
    try:
        browse([int(m) for m, _ in retrieve_movies(text, 10)])
    except Exception as e:
        print("The AI search is not available right now:", e)

def open_movie(mid):
    """Show movie (getDetails): prints the details and lets the viewer add it to the watchlist,
    rate it, play it (viewing history) or show similar movies.
    Input: mid (int) movie id. Output: None."""
    row = query("""
        SELECT title, plotSummary,
               (SELECT GROUP_CONCAT(actorName, ', ') FROM MovieCast WHERE movieLensMovieID = :m),
               (SELECT ROUND(AVG(stars), 1) FROM MovieLensRatingDataset WHERE movieLensMovieID = :m)
        FROM MovieLensMovie WHERE movieLensMovieID = :m""", {"m": mid})
    if not row:
        return print("No movie with that id.")
    title, plot, cast, avg = row[0]
    print_movies([mid])
    print(f"  Average {avg or '-'}/5   Cast: {cast or '-'}\n  {plot or 'No plot summary.'}")

    choice = input("W: Add to watchlist, R: Rate, P: Play, S: Similar movies, Enter: Back\n>: ").strip().upper()
    
    if choice in ("W", "R", "P") and not logged_in("viewer"):
        return
    
    if choice == "W":
        execute("INSERT OR IGNORE INTO Watchlist (userID, movieLensMovieID) VALUES (?, ?)", (current_user, mid))
        print("Added to watchlist.")
    
    elif choice == "R":
        stars = input("Stars 1-5: ").strip()
        if stars not in ("1", "2", "3", "4", "5"):
            return print("Stars must be 1-5.")
        execute("INSERT OR REPLACE INTO Rating (userID, movieLensMovieID, stars) VALUES (?, ?, ?)", (current_user, mid, int(stars)))
        print("Rating saved.")
    
    elif choice == "P":
        execute("INSERT INTO ViewingHistory (userID, movieLensMovieID) VALUES (?, ?)", (current_user, mid))
        print(f"Now streaming {title}... (added to viewing history)")
    
    elif choice == "S":
        browse(similar_to_movies([mid], 10))

def home_feed():
    """Personalized home feed: recommendations from every strategy via the RecommendationEngine,
    with the trending fallback, and how long it took (requirement: under 500 ms).
    Input: none. Output: None."""
    if not logged_in("viewer"):
        return
    start = time.perf_counter()
    feed = engine.get_recommendation(current_user, k=5)
    print(f"(feed loaded in {(time.perf_counter() - start) * 1000:.0f} ms)")
    for name, (ids, used_fallback) in feed.items():
        print(f"\n{name}" + ("  (trending titles instead)" if used_fallback else ""))
        print_movies(ids)
    mid = input("Movie id to open (Enter = Back): ").strip()
    if mid.isdigit():
        open_movie(int(mid))

def show_watchlist():
    """Shows the viewer's watchlist (Watch Later list).
    Input: none. Output: None."""
    if logged_in("viewer"):
        browse([r[0] for r in query("SELECT movieLensMovieID FROM Watchlist WHERE userID = ? ORDER BY addedAt", (current_user,))])

# Curator tools
def edit_movie_details(mid):
    """Asks for a movie's release year, plot, genres and cast and saves what was entered
    (Enter keeps the current value; cast members are added).
    Input: mid (int) movie id. Output: None."""
    year = input("Release year (Enter = Keep): ").strip()
    if year.isdigit():
        execute("UPDATE MovieLensMovie SET releaseYear = ? WHERE movieLensMovieID = ?", (int(year), mid))
    plot = input("Plot summary (Enter = Keep): ").strip()
    if plot:
        execute("UPDATE MovieLensMovie SET plotSummary = ? WHERE movieLensMovieID = ?", (plot, mid))

    genres = [
        g.strip().lower() for g 
        in input("Genres, comma separated (Enter = Keep): ").split(",") 
        if g.strip().lower() in c.all_movielens_genres]
    
    if genres:
        execute("DELETE FROM Genre WHERE movieLensMovieID = ?", (mid,))
        execute("INSERT INTO Genre (movieLensMovieID, genreName) VALUES (?, ?)", [(mid, g) for g in genres], many=True)
    while actor := input("Add cast member, actor name (enter = done): ").strip():
        execute("""INSERT OR REPLACE INTO MovieCast (movieLensMovieID, actorName, characterName, actorAge, actorDOB)
                   VALUES (?, ?, ?, ?, ?)""",
                (mid, actor, input("  Character: ").strip() or None, int(input("  Age: ")), input("  Date of birth (YYYY-MM-DD): ").strip()))

def add_movie():
    """Curator tool: adds a new movie to the catalog.
    Input: none (reads the details from the terminal). Output: None."""
    if not logged_in("curator"):
        return
    title = input("Title: ").strip()
    if not title:
        return print("A title is required.")
    mid = query("SELECT COALESCE(MAX(movieLensMovieID), 0) + 1 FROM MovieLensMovie")[0][0]
    execute("INSERT INTO MovieLensMovie (movieLensMovieID, title, releaseYear) VALUES (?, ?, ?)",
            (mid, title, c.if_no_year_in_movie_lens_title))
    edit_movie_details(mid)
    print("Movie has been added:")
    print_movies([mid])

def update_movie():
    """Curator tool: updates the title, release year, plot genres and cast of a existing movie.
    Input: none (reads the movie id and new values from the terminal). Output: None."""
    if not logged_in("curator"):
        return
    mid = input("Movie id: ").strip()
    if not mid.isdigit() or not query("SELECT 1 FROM MovieLensMovie WHERE movieLensMovieID = ?", (int(mid),)):
        return print("The is no movie with that id.")
    print_movies([int(mid)])
    title = input("Title (Enter = Keep): ").strip()
    if title:
        execute("UPDATE MovieLensMovie SET title = ? WHERE movieLensMovieID = ?", (title, int(mid)))
    edit_movie_details(int(mid))
    print("Movie updated:")
    print_movies([int(mid)])

# Internal Dashboard for data analyst
def run_evaluation():
    """Lets an analyst start a batch evaluation of a strategy on the MovieLens history and shows
    Precision@K, Recall@K and Hit Rate.
    Input: none (reads the choices from the terminal). Output: None."""
    if not logged_in("analyst"):
        return
    options = evaluation.strategies_to_evaluate(engine)
    names = list(options)
    for i, name in enumerate(names, start=1):
        print(f"{i}: {name}")
    name = names[int(input("Strategy: ")) - 1]
    k = int(input("K (enter = 10): ") or 10)
    n_users = int(input("Number of test users (Enter = 100): ") or 100)
    print("Evaluating...")
    evaluation.print_reports([evaluation.run_evaluation(name, options[name], k, n_users)])

def show_reports():
    """Shows every saved evaluation, oldest first, so analysts can track performance over time.
    Input: none. Output: None."""
    if logged_in("analyst"):
        evaluation.print_reports(evaluation.saved_reports())

# Start
def main():
    """Starts the platform: checks main.db, loads the recommenders and runs the menu until exit.
    Input: none (simulate-ai-delay). Output: None."""
    
    global engine, popularity
    
    if not c.path_main_db.exists():
        return print(f"{c.path_main_db} not found, run setup.py first.")
    
    engine = build_engine()
    popularity = {m: i for i, m in enumerate(popular_movie_ids())}
    
    if "--simulate-ai-delay" in sys.argv:
        for strategy in engine.strategies.values():
            if type(strategy).__name__ == "SemanticAIRecommender":
                strategy.recommend = lambda v, k: time.sleep(5) or []  # The AI service hangs
        print("Force a slow AI to make the homefeed fallback on trending titles.")

    actions = {"1": register_user, "2": login_user, "4": search_movies, "5": initial_preferences,
               "6": home_feed, "7": show_watchlist, "8": add_movie, "9": update_movie,
               "10": run_evaluation, "11": show_reports}
    while True:
        print("\n============",
              f"Logged in as {current_user} ({current_role})" if current_user else "Not logged in",
              "1: Register account", "2: Log in with existing account", "3: Exit platform",
              "4: Search / browse movies", "5: Choose favorite genres and films",
              "6: Home feed (recommendations)", "7: My watchlist",
              "8: Add movie (curators)", "9: Update movie (curators)",
              "10: Run evaluation (analysts)", "11: Evaluation results (analysts)",
              "============", sep="\n")
        user_inp = input(">: ").strip()
        if user_inp == "3":
            break
        try:
            actions[user_inp]() if user_inp in actions else print("Choose 1-11.")
        except Exception as e:
            print("Error:", e)
    engine.pool.shutdown(wait=False, cancel_futures=True)

if __name__ == "__main__":
    main()
