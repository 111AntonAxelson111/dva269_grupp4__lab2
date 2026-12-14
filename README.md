MovieMind — Group 4 (DVA269 Lab 2)
System Overview
MovieMind is a movie streaming and recommendation platform built as a terminal application in Python. The system uses real movie data from the MovieLens 20M dataset combined with plot summaries from the IMDB/TMDB 1M movie metadata dataset. Based on our UML Use Case, Component, Class, Activity, and Sequence diagrams, we built a modular, terminal-based movie platform supporting three user roles:

Viewer: Creates an account (with passwords securely hashed using salted PBKDF2-SHA256) and logs in. On their first visit, new viewers choose favorite genres and films so the recommendation engine can immediately provide relevant suggestions. Viewers can search and browse the catalog, inspect movie details, save movies to their personal "Watch Later" list (Watchlist), rate movies on a 1–5 star scale, stream movies (recorded in ViewingHistory), and browse a personalized home feed that adapts to their habits.
Curator: Adds new movies to the catalog and updates metadata for existing movies, including title, release year, plot summary, genres, and cast members.
Data Analyst: Uses the internal dashboard to run automated batch evaluations on historical MovieLens ratings, computing Precision@K, Recall@K, Hit Rate, and latency (Avg ms and p95 ms), and inspects saved evaluation reports to track algorithm performance over time.
The recommendation engine uses a modular Strategy-pattern architecture (Recommendations interface in recommend.py), allowing new strategies to be plugged into build_engine() without modifying core services:

Attribute-based (AttributeRecommender): Matches movies based on the viewer's favorite genres, ratings, watchlist, and viewing history.
Semantic AI (SemanticAIRecommender): Matches movie plot summaries semantically using vector embeddings (BAAI/bge-small-en-v1.5) and cosine similarity to find films with plots similar to movies the viewer liked.
Trending Fallback (TrendingFallbackRecommender): If the AI service or another strategy fails, returns empty, or exceeds the latency budget (450 ms timeout to guarantee home feed loads under 500 ms), the home feed smoothly falls back to displaying popular trending titles.
Environment & Prerequisites
Python: Python 3.10 or higher (uses PEP 604 union type hints such as str | None, functools.cache, and assignment expressions).
Database: SQLite 3 (included with Python's standard library via sqlite3).
Python Libraries (listed in requirements.txt):
fastembed==0.9.1 — text embedding model (BAAI/bge-small-en-v1.5) used for generating plot embeddings and semantic search queries.
numpy>=1.26 — vector storage and cosine similarity calculations for embeddings and genre scoring.
icecream>=2.1 — diagnostic output helper used in recommend.py.
Disk Space: ~2.3 GB total once both raw datasets, SQLite databases, and embeddings are in place.
Optional: Git (for cloning the repository).
Datasets
Two Kaggle datasets are combined via their shared imdbId field:

MovieLens 20M Dataset (movies, genres, IMDb/TMDB links, and historical ratings for batch evaluations):
https://www.kaggle.com/datasets/grouplens/movielens-20m-dataset
IMDB & TMDB Movie Metadata Big Dataset (1M) (used to enrich MovieLens titles with plot summaries):
https://www.kaggle.com/datasets/shubhamchandra235/imdb-and-tmdb-movie-metadata-big-dataset-1m/data
Note on Embeddings: Precomputed plot summary embeddings (embeddings/embeddings.npy, embeddings/embeddings_movieids.npy, and embeddings/embeddings_extra_metadata.json, built with BAAI/bge-small-en-v1.5) are already included in the repository. Using them is recommended because recomputing all 26,835 plot vectors from scratch takes significantly longer.

File Tree (When setup.py Has Been Executed and server.py Is Ready to Be Used)
Size         Hierarchy
──────────   ─────────
             ├───embeddings.py
             ├───evaluation.py
393,15 MB    ├───main.db
             ├───movie_populate.py
             ├───README.md
             ├───recommend.py
             ├───requirements.txt
             ├───second.db
             ├───server.py
             ├───setup.py
             ├───shared.py
             │
1,79   GB    ├───data
949,91 MB    │   ├───IMDB_TMDB_PLOT_SUMMARIES
28,6   KB    │   │   ├───!notes.txt
949,88 MB    │   │   └───IMDB TMDB Movie Metadata Big Dataset (1M).csv
885,45 MB    │   └───MOVIELENS
2,55   KB    │       ├───!notes.txt
204,39 MB    │       ├───genome_scores.csv
19,89  KB    │       ├───genome_tags.csv
526,69 KB    │       ├───link.csv
1,42   MB    │       ├───movie.csv
658,37 MB    │       ├───rating.csv
20,72  MB    │       └───tag.csv
             │
39,92  MB    ├───embeddings
117     B    │   ├───embeddings_extra_metadata.json
629,07 KB    │   ├───embeddings_movieids.npy
39,31  MB    │   └───embeddings.npy
             │
             ├───info
             │   ├───G04Lab1.pdf
             │   ├───G04Lab2.asta
             │   ├───lab1__astah_class0.png
             │   ├───lab1__astah_class1.png
             │   ├───lab1__astah_component.png
             │   ├───lab1__astah_usecase.png
             │   ├───movielens_download_page.png
             │   └───plot_summaries_dataset.png
             │
             └───testing_and_analyse
                 ├───view_database.py
                 └───view_rows__IMDB_TMDB_MOVIES_CSV.py


Files    Folders    Total Items    Total Size
─────    ───────    ───────────    ──────────
40       8          48             2,26   GB
Execution Guide (How to Make It Work on Your System)
1. Download the Project
With Git installed
Open a terminal in the directory where you want to store the project.
Clone the repository and enter the project folder:
git clone https://github.com/111AntonAxelson111/dva269_grupp4__lab2.git
cd dva269_grupp4__lab2
Without Git installed
Download the repository files from GitHub (Code → Download ZIP) and extract them into a folder.
Open a terminal inside the extracted project root folder.
2. Install Python Dependencies
(Optional but recommended) Create and activate a virtual environment, then install the required packages:

python -m venv .venv
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# macOS / Linux:
source .venv/bin/activate

pip install -r requirements.txt
3. Download and Place the Datasets
Download the MovieLens 20M dataset from https://www.kaggle.com/datasets/grouplens/movielens-20m-dataset and place the .csv files (genome_scores.csv, genome_tags.csv, link.csv, movie.csv, rating.csv, tag.csv) inside:
data/MOVIELENS/
Download the IMDB & TMDB Movie Metadata Big Dataset (1M) from https://www.kaggle.com/datasets/shubhamchandra235/imdb-and-tmdb-movie-metadata-big-dataset-1m/data and place IMDB TMDB Movie Metadata Big Dataset (1M).csv inside:
data/IMDB_TMDB_PLOT_SUMMARIES/
4. Build the Databases (setup.py)
Run the setup script from the project root:

python setup.py
setup.py will:

Verify all required folders and dataset files exist (offering to open the Kaggle download page if anything is missing).
Create and populate main.db with MovieLens movies, genres, IMDb/TMDB IDs, historical ratings (5,000,000 rows), and matched plot summaries.
Ask whether to generate plot embeddings ([y/n]) — answer n to use the precomputed embeddings already included in embeddings/.
Initialize second.db for platform user accounts, preferences, watchlists, ratings, viewing history, and evaluation reports.
5. Run the MovieMind Platform (server.py)
Start the interactive terminal application:

python server.py
To demonstrate the automatic Trending Fallback when the AI recommendation service is delayed/unavailable (triggers the 450 ms timeout):

python server.py --simulate-ai-delay
Terminal Menu Navigation (server.py)
Once running, select menu options 1–11:

Option	Feature	Role Required
1	Register account (1: viewer, 2: curator, 3: data analyst)	Any (not logged in)
2	Log in with existing account (prompts initial favorite genres/films on a viewer's first visit)	Any
3	Exit platform	Any
4	Search / browse movies by title or genre (falls back to AI semantic search if not found)	Any
5	Choose / update favorite genres and films	Viewer
6	Personalized home feed (displays recommendations + load time in ms)	Viewer
7	View personal Watchlist ("Watch Later")	Viewer
8	Add a new movie (title, release year, plot summary, genres, cast)	Curator
9	Update an existing movie's metadata	Curator
10	Run a batch evaluation on a strategy (choose strategy, K, and number of users)	Data Analyst
11	View saved evaluation reports over time	Data Analyst
When opening a movie by its ID from search, the home feed, or the watchlist, viewers can also press:

W — Add movie to Watchlist
R — Rate movie (1–5 stars)
P — Play / stream movie (adds entry to Viewing History)
S — Show semantically similar movies
6. Run the Standalone Benchmark (evaluation.py)
You can run the automated benchmark directly from the command line (in addition to triggering evaluations from the Data Analyst dashboard in server.py):

# Default benchmark (200 MovieLens users, K = 10)
python evaluation.py

# Custom number of test users and cutoff K
python evaluation.py --users 100 --k 5
Benchmark Results
Evaluation Setup
The benchmark (python evaluation.py) evaluates all recommendation strategies and the combined Home Feed on 200 MovieLens users (sampled deterministically with seed=42 among users with 20–500 historical ratings) at K = 10:

Each user's ratings in MovieLensRatingDataset are ordered chronologically and split 80% history / 20% holdout.
Movies in the 20% holdout rated ≥ 4 stars are treated as the ground-truth relevant set.
Every strategy is measured on Precision@K, Recall@K, Hit Rate, Avg latency (ms), and p95 latency (ms), and results are persisted to the EvaluationReport table in second.db.
Results (python evaluation.py, 200 users, K = 10)
Date	Strategy	K	Users	Precision@K	Recall@K	Hit Rate	Avg ms	p95 ms
now	Based on your genres	10	200	0.010	0.011	0.090	9.8	18.8
now	AI picks: similar plots to movies you liked	10	200	0.000	0.000	0.000	13.0	15.5
now	Trending (fallback)	10	200	0.062	0.066	0.395	1.0	1.2
now	Home feed (all strategies)	10	200	0.008	0.008	0.070	17.1	19.2
Home feed p95 load time: 19 ms → requirement (< 500 ms) met.

Analysis of Results
Performance / Latency Requirement Met: The non-functional requirement of loading the personalized home feed in under 500 ms is easily satisfied. The combined home feed achieves an average latency of 17.1 ms and a p95 latency of 19.2 ms, enabled by precomputed embeddings (embeddings.npy), cached movie/popularity lookups, and concurrent strategy execution via ThreadPoolExecutor.
Trending (fallback): Achieves the highest offline scores (Precision@10: 0.062, Recall@10: 0.066, Hit Rate: 0.395) in 1.0 ms average latency. In offline MovieLens holdout benchmarks, popularity-based methods naturally score highest because the most heavily rated blockbuster films are disproportionately likely to appear in a user's held-out ratings.
Based on your genres (AttributeRecommender): Achieves Precision@10: 0.010, Recall@10: 0.011, and Hit Rate: 0.090 in 9.8 ms average latency (p95: 18.8 ms), personalizing rankings across candidate movies based on each viewer's genre preferences and ratings.
AI picks (SemanticAIRecommender): Runs in 13.0 ms average latency (p95: 15.5 ms), scoring 0.000 on this strict historical holdout metric. Because it searches purely by plot-embedding similarity across all 26,835 embedded movies (comparing against the mean vector of a user's liked movies) without popularity weighting, it tends to surface lesser-known/niche movies with semantically similar plots that rarely overlap with the specific subset of films a user happened to rate in MovieLens—making it complementary for long-tail discovery rather than matching popular holdout items.
Home feed (all strategies): Interleaves recommendations from both personalized strategies, delivering Precision@10: 0.008, Recall@10: 0.008, and Hit Rate: 0.070 while combining genre matching and semantic plot discovery well within the 500 ms response time budget.
About the Files
server.py
The main entry point that runs the MovieMind terminal platform. Implements the CLI client, User & Account Service (registration, salted PBKDF2-SHA256 login, role checks, initial preferences), Movie Catalog Service (search, browse, movie details, watchlist, ratings, viewing history, personalized home feed), Curator tools (add/update movies), and the Data Analyst internal dashboard (run evaluations and view reports). Supports --simulate-ai-delay to test the trending fallback.

setup.py
Builds the system from scratch so server.py and evaluation.py are ready to run. Verifies dataset paths, creates and populates main.db using movie_populate.py, optionally invokes embeddings.py to generate embeddings if missing, and initializes second.db.

shared.py
Shared configuration and database helpers used across the project. Contains the Config dataclass (file paths, embedding model name, genre list, and SQLite schemas for main.db and second.db), terminal formatting/prompt utilities, and connect() / query() / execute() helpers that attach main.db alongside second.db.

movie_populate.py
Used by setup.py to parse the MovieLens and IMDB/TMDB CSV datasets and populate main.db with movies, genres, IMDb/TMDB links, historical ratings, and plot summaries.

embeddings.py
Creates and queries vector embeddings for movie plot summaries using fastembed (BAAI/bge-small-en-v1.5). Provides create_embeddings() (used by setup.py if embeddings do not exist), retrieve_movies() (semantic text search used when catalog search finds no title/genre match), and similar_to_movies() (fast dot-product similarity over saved .npy vectors used by SemanticAIRecommender).

recommend.py
Implements the modular recommendation engine (RecommendationEngine, build_engine()) and the Recommendations strategy interface along with AttributeRecommender, SemanticAIRecommender, and TrendingFallbackRecommender. Also contains data models (Movie, UserData) and genre-vector scoring logic (recommend_sort).

evaluation.py
Implements the offline Evaluation Service and standalone benchmark script. Splits historical MovieLens user ratings chronologically (80/20), computes Precision@K, Recall@K, Hit Rate, Avg ms, and p95 ms, prints formatted markdown tables, and stores reports in EvaluationReport (second.db).

requirements.txt
Lists the external Python packages (fastembed, numpy, icecream) needed to run the project on an independent machine.

main.db & second.db
SQLite 3 databases generated by setup.py:

main.db stores the movie catalog (MovieLensMovie, Genre, MovieCast) and historical MovieLens ratings (MovieLensRatingDataset).
second.db stores platform users (User), FavoriteGenre, Watchlist, Rating, ViewingHistory, and EvaluationReport.
Folder data/
Stores the two raw Kaggle datasets (data/MOVIELENS/ and data/IMDB_TMDB_PLOT_SUMMARIES/), joined via imdbId when building main.db.

Folder embeddings/
Stores the output of create_embeddings() from embeddings.py:

embeddings_extra_metadata.json — model name (BAAI/bge-small-en-v1.5), array shape ([26835, 384]), and creation timestamp.
embeddings_movieids.npy & embeddings.npy — aligned NumPy arrays mapping each row index to a MovieLens movie ID and its 384-dimensional plot-summary embedding vector.
Folder info/
Stores project documentation and UML diagrams from Lab 1 and Lab 2 (G04Lab1.pdf, G04Lab2.asta, Astah diagram PNGs, and dataset screenshots).

Folder testing_and_analyse/
Utility scripts (view_database.py, view_rows__IMDB_TMDB_MOVIES_CSV.py) for inspecting main.db contents and raw IMDB/TMDB CSV rows during development and debugging.