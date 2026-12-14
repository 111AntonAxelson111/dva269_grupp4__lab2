from dataclasses import dataclass
from pathlib import Path

def make_green_terminal(text:str)->str:
    """Colors text green in the terminal. Input: text (str). Output: str with color codes."""
    return f"\033[32m{text}\033[0m"

def make_yellow_terminal(text:str)->str:
    """Colors text yellow in the terminal. Input: text (str). Output: str with color codes."""
    return f"\033[33m{text}\033[0m"

def make_red_terminal(text:str)->str:
    """Gives text a red background in the terminal. Input: text (str). Output: str with color codes."""
    return f"\033[41m{text}\033[0m"

def ask_user_yes_or_no(text):
    """Asks a yes/no question until the user answers y or n.
    Input: text (str) the question. Output: bool, True for y."""
    while True:
        try:
            print(f"{text}? [y/n]")
            inp = input(">").strip().lower()
            if inp=="y":
                return True
            if inp=="n":
                return False
        except:
            s:str=make_red_terminal(f"\nNot valid input:{inp}\n")
            print(s)












@dataclass(frozen=True)
class Config:
    
    path_testing_and_analyze_folder :Path = Path(r"testing_and_analyse")
    path_embeddings_result_folder   :Path = Path(r"embeddings")
    path_MOVIELENS_folder           :Path = Path(r"data/MOVIELENS")
    path_IMDB_PLOTSUMMARIES_folder  :Path = Path(r"data/IMDB_TMDB_PLOT_SUMMARIES")

    path_server_script         :Path = Path(r"server.py")
    path_setup_script          :Path = Path(r"setup.py")
    path_movie_populate_script :Path = Path(r"movie_populate.py")
    
    path_analyse_plotsummaries_dataset_script :Path = Path(r"testing_and_analyse/view_rows__IMDB_TMDB_MOVIES_CSV.py")
    
    path_CMU_characters_metadata :Path = Path(r"data/CMU/character.metadata.tsv")     
    path_CMU_movie_metadata      :Path = Path(r"data/CMU/movie.metadata.tsv")     
    path_CMU_Name_clusters       :Path = Path(r"data/CMU/name.clusters.txt")      
    path_CMU_plot_summaries      :Path = Path(r"data/CMU/plot_summaries.txt")       
    path_CMU_tvtropes_clusters   :Path = Path(r"data/CMU/tvtropes.clusters.txt")      
    
    
    path_MOVIELENS_genome_score  :Path = Path(r"data/MOVIELENS/genome_scores.csv")
    path_MOVIELENS_genome_tags   :Path = Path(r"data/MOVIELENS/genome_tags.csv")
    path_MOVIELENS_link          :Path = Path(r"data/MOVIELENS/link.csv")
    path_MOVIELENS_movie         :Path = Path(r"data/MOVIELENS/movie.csv")
    path_MOVIELENS_rating        :Path = Path(r"data/MOVIELENS/rating.csv")
    path_MOVIELENS_tag           :Path = Path(r"data/MOVIELENS/tag.csv")
    
    path_IMDB_PLOTSUMMARIES       :Path = Path(r"data/IMDB_TMDB_PLOT_SUMMARIES/IMDB TMDB Movie Metadata Big Dataset (1M).csv")

    path_main_db    :Path = Path(r"main.db")
    path_user_db    :Path = Path(r"second.db")  # users and user data, see schema_user_db

    path_embeddings                :Path = Path(r"embeddings/embeddings.npy")
    path_embeddings_movieids       :Path = Path(r"embeddings/embeddings_movieids.npy")
    path_embeddings_extra_metadata :Path = Path(r"embeddings/embeddings_extra_metadata.json")
    embedding_model_name = "BAAI/bge-small-en-v1.5"  

    num_expected_rows_in__movie_metadata_1M :int = 1_072_257
    num_expected_rating_rows_in_db    :int = 5_000_000 
    num_expected_plot_summaries_in_db :int = 27_278
    num_expected_movies_with_imdb     :int = 27_278
    
    if_no_year_in_movie_lens_title :int = 1000
    if_no_tmdbID :int = 123456789123456789
    
    
    min_rating = 0
    max_rating = 5
    
    all_movielens_genres =( 
        "action"     ,
        "adventure"  ,
        "animation"  ,
        "children"   ,
        "comedy"     ,
        "crime"      ,
        "documentary",
        "drama"      ,
        "fantasy"    ,
        "film-noir"  ,
        "horror"     ,
        "imax"       ,
        "musical"    ,
        "mystery"    ,
        "romance"    ,
        "sci-fi"     ,
        "thriller"   ,
        "war"        ,
        "western"    ,
    )
    
    
    
    
    

    schema_db = """

PRAGMA foreign_keys = ON;


CREATE TABLE IF NOT EXISTS User (
    userID         TEXT PRIMARY KEY,
    email          TEXT NOT NULL UNIQUE,
    passwordHash   TEXT NOT NULL,
    
    role           TEXT NOT NULL CHECK (role IN ( 'viewer','curator','analyst' )),
    departmentName TEXT,  -- Curator
    employeeId     TEXT   -- DataAnalyst 
);


CREATE TABLE IF NOT EXISTS MovieLensMovie (
    movieLensMovieID     INTEGER PRIMARY KEY,
    imdbID      INTEGER UNIQUE,
    tmdbID      INTEGER UNIQUE,
    title       TEXT NOT NULL,
    plotSummary TEXT,
    releaseYear INTEGER
);

CREATE TABLE IF NOT EXISTS Genre (
    genreID            INTEGER PRIMARY KEY,
    movieLensMovieID   INTEGER NOT NULL,
    genreName          TEXT NOT NULL,
    
    UNIQUE(movieLensMovieID, genreName),
    FOREIGN KEY (movieLensMovieID) 
        REFERENCES MovieLensMovie(movieLensMovieID) 
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS MovieCast (       
    castID        INTEGER PRIMARY KEY,
    movieLensMovieID       INTEGER NOT NULL,
    actorName     TEXT NOT NULL,
    characterName TEXT,
    actorGender   TEXT CHECK (actorGender IN ( 'M','F' )),       
    actorAge      INTEGER NOT NULL,
    actorDOB      TEXT NOT NULL,
    
    UNIQUE(movieLensMovieID, actorName, characterName),
    FOREIGN KEY (movieLensMovieID) 
        REFERENCES MovieLensMovie(movieLensMovieID) 
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS MovieLensRatingDataset (
    datasetRatingID   INTEGER PRIMARY KEY,     -- Unique id for each row
    datasetUserID     INTEGER NOT NULL,        -- MovieLens user id 
    movieLensMovieID  INTEGER NOT NULL,        -- sam id as MovieLensMovie 
    stars             REAL NOT NULL CHECK (stars BETWEEN 0.5 AND 5.00), -- rating for the entry
    datasetTimestamp  TEXT NOT NULL,           -- time that the rating was made
    
    UNIQUE (datasetUserID, movieLensMovieID),
    
    FOREIGN KEY (movieLensMovieID) 
        REFERENCES MovieLensMovie(movieLensMovieID) 
        ON DELETE CASCADE
);





CREATE INDEX IF NOT EXISTS idx_movie_imdb
ON MovieLensMovie(imbdID);

CREATE INDEX IF NOT EXISTS idx_movie_title   
ON MovieLensMovie(title);

CREATE INDEX IF NOT EXISTS idx_movie_year     
ON MovieLensMovie(releaseYear);

CREATE INDEX IF NOT EXISTS idx_genre_name     
ON Genre(genreName);

CREATE INDEX IF NOT EXISTS idx_rating_movie
ON MovieLensRatingDataset(movieLensMovieID);

CREATE INDEX IF NOT EXISTS idx_rating_user    
ON MovieLensRatingDataset(datasetUserID);


"""

    # Users and userdata, kept in second.db so main.db (the movie data) 
    schema_user_db = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS User (
    userID         TEXT PRIMARY KEY,
    email          TEXT NOT NULL UNIQUE,
    passwordHash   TEXT NOT NULL,  -- "salt$hash", PBKDF2-SHA256
    role           TEXT NOT NULL CHECK (role IN ('viewer', 'curator', 'analyst')),
    departmentName TEXT,           -- curators
    employeeId     TEXT            -- data analysts
);

CREATE TABLE IF NOT EXISTS FavoriteGenre (
    userID    TEXT NOT NULL REFERENCES User(userID) ON DELETE CASCADE,
    genreName TEXT NOT NULL,
    PRIMARY KEY (userID, genreName)
);

CREATE TABLE IF NOT EXISTS Watchlist (
    userID           TEXT    NOT NULL REFERENCES User(userID) ON DELETE CASCADE,
    movieLensMovieID INTEGER NOT NULL,
    addedAt          TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (userID, movieLensMovieID)
);

CREATE TABLE IF NOT EXISTS Rating (
    userID           TEXT    NOT NULL REFERENCES User(userID) ON DELETE CASCADE,
    movieLensMovieID INTEGER NOT NULL,
    stars            INTEGER NOT NULL CHECK (stars BETWEEN 1 AND 5),
    ratedAt          TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (userID, movieLensMovieID)
);

CREATE TABLE IF NOT EXISTS ViewingHistory (
    userID           TEXT    NOT NULL REFERENCES User(userID) ON DELETE CASCADE,
    movieLensMovieID INTEGER NOT NULL,
    watchedAt        TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS EvaluationReport (   -- track analyst evaluations ove time
    reportID       INTEGER PRIMARY KEY,
    strategy       TEXT    NOT NULL,
    evaluationDate TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    k              INTEGER NOT NULL,
    nUsers         INTEGER NOT NULL,
    precisionAtK   REAL    NOT NULL,
    recallAtK      REAL    NOT NULL,
    hitRate        REAL    NOT NULL,
    avgLatencyMs   REAL    NOT NULL,
    p95LatencyMs   REAL    NOT NULL
);
"""

import sqlite3

def connect():
    """Opens second.db (users, user data) with main.db (movies) attached. That way, queries can use the
    tables of both by name. User tables are created if missing.
    Input: none. Output: sqlite3.Connection (close it after use)."""
    conn = sqlite3.connect(Config.path_user_db)
    conn.executescript(Config.schema_user_db)
    conn.execute("ATTACH DATABASE ? AS movielens", (str(Config.path_main_db),))
    return conn

def query(sql, params=()):
    """Runs a SELECT. Input: sql (str), params (tuple or dict). Output: list of row tuples."""
    conn = connect()
    try:
        return conn.execute(sql, params).fetchall()
    finally:
        conn.close()

def execute(sql, params=(), many=False):
    """Runs an INSERT/UPDATE/DELETE and commits it.
    Input: sql (str), params (tuple/dict, or a list of them when many=True), many (bool).
    Output: None."""
    conn = connect()
    try:
        with conn:
            (conn.executemany if many else conn.execute)(sql, params)
    finally:
        conn.close()
