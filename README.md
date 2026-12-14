# MovieMind - Group 4 (DVA269 Lab 2)

# System Overview
MovieMind is a movie streaming and recommendation platform built as a terminal application in Python the system uses real movie data from the MovieLens 20M dataset combined with plot summaries from the IMDB/TMDB 1M metadata dataset. We have constructed a use case, component, class, activity diagram and sequence which we have followed to build a functional terminal-based movie platform.

The platform supports three users, viewer, curator and data analyst. 

As a viewer, you start out by creating an account and on your first log in you choose your favorite genres to make the recommendationssytems give accurate recommendations. You can then start browsing and search through the catalog while building your own watch later list, viewing history and rate movies meanwhile a recommendations system adapts to your viewing habits. 

The curator adds new movies and updates the metadata of the ones already in teh catalog. This could be by altering the title, genre, cast, release year, plot and/or summary.

The data analyst runs batch evaualtions on MovieLens ratings to compute Precision@K, Recall@K, Hit Rate and latency.

The recommendation systems have different strategies, attribute-based where it matches the genre to other movies with the same genre. The other strategy is the SemanticAIRecommender where it matches the plot summaries to movies with a similar plot. If the AI staregy fails, the homefeed falls back to showing the trending movies. 


# Environment & Prerequisites
* **Python**: 3.10 or newer (tested on Python 3.13 on Windows; SQLite is included with Python).
* **Libraries** (`requirements.txt`):
  * `fastembed==0.9.1`
  * `numpy>=1.26`
  * `icecream>=2.1`
* **Disk space**: ~2.3 GB for the datasets and SQLite databases.


# Dataset

Plot summaries (IMDB/TMDB 1M):
https://www.kaggle.com/datasets/shubhamchandra235/imdb-and-tmdb-movie-metadata-big-dataset-1m/data

MovieLens 20M dataset:
https://www.kaggle.com/datasets/grouplens/movielens-20m-dataset

The MovieLens dataset provides movie titles, genres, links, and rating history for popularity and batch evaluations. Both datasets share IMDb IDs, which are used to attach plot summaries to MovieLens movies.


# File tree when setup.py has been executed and server.py is ready to be used
```
Hierarchy
─────────
├───embeddings.py
├───evaluation.py
├───main.db                  (created by setup.py)
├───movie_populate.py
├───README.md
├───recommend.py
├───requirements.txt
├───second.db                (created by setup.py)
├───server.py
├───setup.py
├───shared.py
│
├───data
│   ├───IMDB_TMDB_PLOT_SUMMARIES
│   │   ├───!notes.txt
│   │   └───IMDB TMDB Movie Metadata Big Dataset (1M).csv
│   └───MOVIELENS
│       ├───!notes.txt
│       ├───genome_scores.csv
│       ├───genome_tags.csv
│       ├───link.csv
│       ├───movie.csv
│       ├───rating.csv
│       └───tag.csv
│
├───embeddings
│   ├───embeddings_extra_metadata.json
│   ├───embeddings_movieids.npy
│   └───embeddings.npy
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
```


# How to make it work on your system (Execution Guide)

## Without git installed

1. Download all the project files from the GitHub repository and unzip them.
2. Open a terminal in the project folder and install dependencies:
   ```bash
   python -m venv .venv
   # Windows PowerShell: .\.venv\Scripts\Activate.ps1
   # macOS / Linux:      source .venv/bin/activate
   pip install -r requirements.txt
   ```
3. Download the MovieLens 20M dataset and place all CSV files in `data/MOVIELENS/`:
   https://www.kaggle.com/datasets/grouplens/movielens-20m-dataset
4. Download the IMDB/TMDB dataset and place `IMDB TMDB Movie Metadata Big Dataset (1M).csv` in `data/IMDB_TMDB_PLOT_SUMMARIES/`:
   https://www.kaggle.com/datasets/shubhamchandra235/imdb-and-tmdb-movie-metadata-big-dataset-1m/data
5. Run `python setup.py` (builds `main.db` and `second.db`; answer `n` when asked to create embeddings since precomputed embeddings are already included in `embeddings/`).
6. Run `python server.py` to start the platform.


## With git installed

1. Open a terminal in the folder where the project should be placed.
2. Clone the repository and enter the folder:
   ```bash
   git clone https://github.com/111AntonAxelson111/dva269_grupp4__lab2.git
   cd dva269_grupp4__lab2
   ```
3. Create a virtual environment and install dependencies:
   ```bash
   python -m venv .venv
   # Windows PowerShell: .\.venv\Scripts\Activate.ps1
   # macOS / Linux:      source .venv/bin/activate
   pip install -r requirements.txt
   ```
4. Download the MovieLens 20M dataset and put the CSV files in `data/MOVIELENS/`:
   https://www.kaggle.com/datasets/grouplens/movielens-20m-dataset
5. Download the IMDB/TMDB dataset and put `IMDB TMDB Movie Metadata Big Dataset (1M).csv` in `data/IMDB_TMDB_PLOT_SUMMARIES/`:
   https://www.kaggle.com/datasets/shubhamchandra235/imdb-and-tmdb-movie-metadata-big-dataset-1m/data
6. Run `python setup.py` (answer `n` for creating embeddings since they are already in `embeddings/`).
7. Run `python server.py`.


## Testing the functionalities in server.py

There are no built-in accounts; create one per role using menu option `1`.

* **1: Register account** - create a Viewer (`1`), Curator (`2`), or Data Analyst (`3`). Passwords are stored as salted PBKDF2-SHA256 hashes in `second.db`.
* **2: Log in** - log in with email and password. On a viewer's first visit, the system asks for favorite genres and films.
* **4: Search / browse movies** - search by title (e.g. `Toy Story`), genre (e.g. `horror`), or press Enter for popular movies. If a title is not in the catalog, the AI suggests similar movies. Open a movie by typing its ID to:
  * `W`: add to watchlist
  * `R`: rate 1-5 stars
  * `P`: play movie (logged to viewing history)
  * `S`: find similar movies
* **5: Choose favorite genres and films** - update viewer preferences anytime.
* **6: Home feed (recommendations)** - displays recommendations from each strategy and prints the total load time in ms.
* **7: My watchlist** - view movies saved to Watch Later.
* **8 & 9: Add / Update movie (curators)** - log in as a curator to add or edit movie metadata and cast.
* **10 & 11: Run evaluation / Evaluation results (analysts)** - log in as a data analyst to run batch evaluations and view saved results over time.
* **Test AI timeout fallback**: run `python server.py --simulate-ai-delay`, log in as a viewer, and open option `6`. The AI row falls back to trending titles after 450 ms so the home feed still loads under 500 ms.


# Benchmark

## How to run the benchmark

1. Make sure `python setup.py` has been run so `main.db` and `second.db` exist.
2. Run the benchmark script from the project folder:
   ```bash
   python evaluation.py --users 200 --k 10
   ```
   (You can also test other values, e.g. `--k 5` or `--users 100`.)
3. To test AI fallback latency, run `python server.py --simulate-ai-delay` and select option `6` as a viewer.

## Benchmark definition

* **Test users**: 200 real MovieLens users (fixed seed `42`) with between 20 and 500 ratings in `main.db`.
* **Split**: temporal 80/20 split per user (oldest 80% used as user history, newest 20% held out as test). Held-out movies rated 4 stars or higher count as relevant.
* **Metrics**: Precision@K, Recall@K, Hit Rate@K (share of users with at least one relevant movie in the top K), average latency (ms), and 95th-percentile latency (ms).

## Benchmark Results

Measured with `python evaluation.py --users 200 --k 10`:
```
| Date       | Strategy                                          | K  | Users | Precision@K 
| 2026-12-14 | Based on your genres (`AttributeRecommender`)     | 10 | 200   | 0.010       
| 2026-12-14 | AI picks: similar plots (`SemanticAIRecommender`) | 10 | 200   | 0.000       
| 2026-12-14 | Trending (`TrendingFallbackRecommender`)          | 10 | 200   | 0.062       
| 2026-12-14 | Home feed (all strategies)                        | 10 | 200   | 0.008       


| Date       | Strategy                                          | Recall@K | Hit Rate | Avg ms | p95 ms |
| 2026-12-14 | Based on your genres (`AttributeRecommender`)     | 0.011    | 0.090    | 9.8    | 18.8   |           
| 2026-12-14 | AI picks: similar plots (`SemanticAIRecommender`) | 0.000    | 0.000    | 13.0   | 15.5   |          
| 2026-12-14 | Trending (`TrendingFallbackRecommender`)          | 0.066    | 0.395    | 1.0    | 1.2    |            
| 2026-12-14 | Home feed (all strategies)                        | 0.008    | 0.070    | 17.1   | 19.2   |          
```



**Summary of results:**
* **Performance (< 500 ms requirement)**: Met. Individual strategies run in 1.2 - 18.8 ms (p95), and the combined parallel home feed loads in **17.1 ms on average (19.2 ms p95)**, well under the 500 ms target. With `--simulate-ai-delay`, the 450 ms timeout triggers the trending fallback and keeps total load time under 500 ms.
* **Accuracy**: `Trending (fallback)` achieves the highest offline accuracy (Hit Rate 0.395) because MovieLens users predominantly rate popular mainstream titles. `Based on your genres` achieves Hit Rate 0.090 by scoring popular unseen candidates against user genre preferences. `AI picks` compares plot embeddings across all 26,839 movies without popularity filtering, so it surfaces lesser-known thematically similar titles that rarely appear in held-out MovieLens logs, complementing the popularity-based strategies in the home feed.


# About the files

## shared.py
Shared code used across the project: the `Config` class (file paths, constants, SQLite schemas for `main.db` and `second.db`), terminal helpers, and database helpers (`connect()`, `query()`, `execute()`) that open `second.db` with `main.db` attached.

## server.py
Main entry point for the MovieMind terminal platform. Implements user registration/login with PBKDF2-SHA256 password hashing, catalog search and browsing, movie details/watchlist/ratings/viewing history, personalized home feed (with `--simulate-ai-delay` option), curator tools, and the analyst evaluation menu.

## setup.py
Builds the system from a clean checkout: checks that the dataset CSVs are in place, creates and populates `main.db`, optionally creates plot embeddings, and initializes `second.db`.

## movie_populate.py
Used by `setup.py` to parse the MovieLens and IMDB/TMDB CSV files and insert movies, genres, links, ratings, and plot summaries into `main.db`.

## embeddings.py
Creates and queries plot embeddings using `fastembed` (`BAAI/bge-small-en-v1.5`). Contains `create_embeddings()`, `retrieve_movies()` (free-text search for missing titles), and `similar_to_movies()` (fast vector lookup using the precomputed `.npy` files). It is recommended to use the precomputed embeddings in `embeddings/` rather than recomputing them.

## recommend.py
Implements the Recommendation System: `recommend_sort()`, the `Recommendations` interface, `AttributeRecommender`, `SemanticAIRecommender`, `TrendingFallbackRecommender`, `RecommendationEngine` (parallel execution with timeout and fallback), and `build_engine()`. New strategies can be added by subclassing `Recommendations` and registering them in `build_engine()`.

## evaluation.py
Implements the Evaluation Service and standalone benchmark (`python evaluation.py --users 200 --k 10`). Runs the temporal 80/20 split on MovieLens users, calculates Precision@K, Recall@K, Hit Rate, and latency, and saves reports to `second.db`.

## main.db & second.db
SQLite databases created by `setup.py` (not committed to Git). `main.db` holds the MovieLens catalog, genres, ratings, and plot summaries; `second.db` holds users, favorite genres, watchlists, user ratings, viewing history, and saved evaluation reports.

## requirements.txt
Lists the required Python packages (`fastembed`, `numpy`, `icecream`) so the environment can be recreated cleanly with `pip install -r requirements.txt`.

## folder data
Stores the raw CSV datasets (`data/MOVIELENS/` and `data/IMDB_TMDB_PLOT_SUMMARIES/`). Both datasets share IMDb IDs used to combine them during `setup.py`.

## folder embeddings
Stores the precomputed output of `create_embeddings()`:
* `embeddings_extra_metadata.json` - model name, shape, and creation timestamp.
* `embeddings.npy` & `embeddings_movieids.npy` - matching NumPy arrays where each row is a movie's plot vector and corresponding MovieLens ID.

## folder info
Stores Lab 1 documentation/diagrams (`G04Lab1.pdf` and PNG exports) and `G04Lab2.asta` (Lab 2 Activity and Sequence diagrams).

## folder testing_and_analyse
Helper scripts (`view_database.py`, `view_rows__IMDB_TMDB_MOVIES_CSV.py`) used to inspect the SQLite database and raw CSV datasets.
