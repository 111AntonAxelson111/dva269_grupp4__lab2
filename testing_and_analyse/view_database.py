import sys
import os

# Scrips uin this folder needs the project root to import shared.py, find main.db and the datasets.
def goto_project_root():
    """Moves to the project root and adds it to sys.path so shared.py, the datasets and main.db can be reached from this subfolder.
    Input: none. Output: None."""
    project_root_abs_path = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    if project_root_abs_path not in sys.path: 
        sys.path.insert(0, project_root_abs_path)  
    os.chdir(project_root_abs_path)      
goto_project_root()

import sqlite3
import os
import csv
import sys
import re
import time
from pathlib import Path
from datetime import datetime
from typing import List,Tuple,Dict,Callable
import webbrowser

import movie_populate
from shared import (
    Config,
    ask_user_yes_or_no,
    make_yellow_terminal,make_green_terminal,make_red_terminal
)
c = Config()

def get_connection(path_db):
    """Opens a database connection with foreign keys on. Input: path_db (Path). Output: sqlite3.Connection."""
    conn = sqlite3.connect(path_db)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def display_from_database(genre:str="", id_A:int=1, id_B:int=1000):
    """Prints the stored data of the movies with ids id_A..id_B, optionally only one genre.
    Input: genre (str, "" = all), id_A (int), id_B (int). Output: list[int] ids of the printed movies."""

    out_lis_movieLensMovieID=[]    

    with get_connection(c.path_main_db) as conn:
        cur = conn.cursor()

        print(make_yellow_terminal(f"\n ---- get MovieLensMovieID {id_A} to {id_B}  ----"))

        cur.execute(
            "SELECT movieLensMovieID, imdbID, tmdbID, title, plotSummary, releaseYear "
            "FROM MovieLensMovie WHERE movieLensMovieID BETWEEN ? AND ? "
            "ORDER BY movieLensMovieID",
            (id_A,id_B),
        )
        rows = cur.fetchall()
        
        retrived_movies_by_id = {row[0]:row for row in rows}


        for id in range(id_A,id_B+1):
            
            if id not in retrived_movies_by_id:
                print(make_red_terminal(f"\n[movie {id} not found]"))
                continue
            
            row = retrived_movies_by_id[id]
            
            movieLensMovieID,imdbID,tmdbID,title,plotSummary,releaseYear = row

            cur.execute(
                "SELECT genreName FROM Genre WHERE movieLensMovieID = ? ORDER BY genreName",
                (id,),
            )
            genre_rows = cur.fetchall()
            retrived_genres = [genre_row[0] for genre_row in genre_rows]

            # filter if genre not incluted
            if ( genre!="" )and( genre not in retrived_genres ):
                continue

            
            out_lis_movieLensMovieID.append(movieLensMovieID)
            
            print(make_green_terminal("\n-------------------------------------------"))
            print(make_green_terminal(f"--- MovieLensMovieID={movieLensMovieID} ---"))
            print(f"movie title       : {title}")
            print(f"movie releaseYear : {releaseYear}")
            print(f"movie imdbID      : {imdbID}")
            print(f"movie tmdbID      : {tmdbID}")
            print(f"movie plotSummary : {make_yellow_terminal(plotSummary)}")
            print(f"movie genres      : {', '.join(retrived_genres) or '-'}")

    return out_lis_movieLensMovieID

def get_all_genres() -> list[str]:
    """Lists the distinct genre names in the database. Input: none. Output: list[str]."""
    
    with get_connection(c.path_main_db) as conn:
        rows = conn.execute(
            "SELECT DISTINCT genreName FROM Genre"
        ).fetchall()
    genres=[ row[0] for row in rows]
    return genres


if __name__ == "__main__":
    
    genres = get_all_genres()
    print(genres)
    
    horror_movies = display_from_database(
                    genre="horror", id_A=8009,id_B=9000
                    )
    horror_movies:List[int]
    print(horror_movies)
