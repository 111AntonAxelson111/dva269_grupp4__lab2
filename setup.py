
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
from shared import Config,ask_user_yes_or_no,make_yellow_terminal,make_green_terminal,make_red_terminal
c = Config()

print(c.path_embeddings_result_folder)
_time_start = time.time()
_time_last  = time.time()
def print_time(s:str|None= None):
    """Prints a message with the seconds since the start and since the last call.
    Input: s (str or None) message. Output: None."""
    try:
        global _time_start, _time_last
        now = time.time()
        print("| ")
        print("| ",s)
        print(f"| Time diff A: {make_yellow_terminal(str(round(now - _time_start)))}")
        print(f"| Time diff B: {make_yellow_terminal(str(round(now - _time_last)))}")
        print("| ")
        _time_last = now
    except Exception:
        pass

def handle_dataset_paths()->None:
    """Checks that every dataset file exists. If one or more is missing, offers to open its download page and exits.
    Input: none. Output: None."""

    def open_url(url):
        """Opens a web page in the browser. Input: url (str). Output: None."""
        webbrowser.open(url)

    plotsummary_paths= [
    c.path_MOVIELENS_folder       ,
    c.path_MOVIELENS_genome_score ,
    c.path_MOVIELENS_genome_tags  ,
    c.path_MOVIELENS_link         ,
    c.path_MOVIELENS_movie        ,
    c.path_MOVIELENS_rating       ,
    c.path_MOVIELENS_tag          
    ]

    for path in plotsummary_paths:
        
        if not(path.exists() or path.is_file()):
            print("The file is missing, you need to download it.")
            print("Path:",path)
            print("Read the README.md and download the files accordingly")
            
            if ask_user_yes_or_no("Do you want to open the download page in a browser?"):
                open_url(r"https://www.kaggle.com/datasets/grouplens/movielens-20m-dataset")
            print()
            print("You need to download the datasets to execute setup.py successfully.")
            print("Press enter to exit")
            input(">")
            sys.exit()
            
    plotsummary_paths= [c.path_IMDB_PLOTSUMMARIES]
    
    for path in plotsummary_paths:
        
        if not(path.exists() or path.is_file()):
            print("The file is missing, you need to download it.")
            print("Path:",path)
            print("Read the README.md and download the files accordingly")
            
            if ask_user_yes_or_no("Do you want to open the download page in a browser?"):
                open_url(r"https://www.kaggle.com/datasets/shubhamchandra235/imdb-and-tmdb-movie-metadata-big-dataset-1m/data")
            print()
            print("You need to download the datasets to execute setup.py.")
            print("Press enter to exit")
            input(">")
            sys.exit()
            
def get_connection(path_db):
    """Opens a database connection with foreign keys on.
    Input: path_db (Path). Output: sqlite3.Connection."""
    conn = sqlite3.connect(path_db)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def handle_database():
    """Creates main.db with the schema and fills it from the datasets. If it exists, the user can choose to rebuild it.
    Input: none. Output: None.
    

    """
    path_db = c.path_main_db
    
    # Check if database already exist
    # User can select to remove the database if they want to redo it from scratch.
    
    # Check if database already exist
    if ( path_db.exists() or path_db.is_file()):
        
        # Ask user if they want to delete database 
        if ask_user_yes_or_no(f"you want to remove file {path_db} "):
            if ask_user_yes_or_no(f"are you sure that you want to delete {path_db} "):
                
                c.path_main_db.unlink() # Delete database
                time.sleep(3)
    

    if not( path_db.exists() or path_db.is_file()):   # Create and populate database if it doesn't exist
        
        
        # Create database with schema from config file
        print_time("initiate database with the schema")
        with get_connection(path_db) as conn:
                conn.executescript(c.schema_db)
        conn.close()
        print(f"Database initialized at {path_db}")
        


        with get_connection(path_db) as conn:
            
            # write titles and year to Movie table
            # write genreNames and movies to Genre table
            print_time("1")
            print(c.path_MOVIELENS_movie)
            movie_populate.movie_and_genre_information(conn,c.path_MOVIELENS_movie)            
            
            # Write imdbID, tmdbID to database
            print_time("2")
            print(c.path_MOVIELENS_link)
            movie_populate.links__tmdbID_and_imdbID(conn,c.path_MOVIELENS_link)

            # Write ratings to database
            print_time("3")
            print(c.path_MOVIELENS_rating)
            movie_populate.ratings(conn,c.path_MOVIELENS_rating)

            # Write plot summaries to database
            print_time("4")
            print(c.path_IMDB_PLOTSUMMARIES)
            movie_populate.plot_summaries(conn,c.path_IMDB_PLOTSUMMARIES)
            
            # Display the database
            print_time("5")
            movie_populate.print_database_info(conn)
            
        conn.close()
    print("Populate complete.")    

def handle_embeddings():
    """Creates the plot embeddings if the user wants and they do not exist yet.
    Input: none. Output: None."""
    # Create embeddings if user says yes and they already do not exist
    if ask_user_yes_or_no("do you want to continue and create embeddings"):
            
        # Wcreate the embeddings
        if not(
            c.path_embeddings.exists()                  # array of embedded movie plotssummaries
            or c.path_embeddings_movieids.exists()      # array of movie ids
            or c.path_embeddings_extra_metadata.exists()  # json file that contain extra info
            ):
            from embeddings import create_embeddings
            create_embeddings()  
        else:
            print("embeddings already exist")
            print("there was no embeddings that was created")
    

def setup():
    """Runs the whole setup: folders, dataset check, main.db, embeddings and second.db (users).
    Input: none. Output: None."""

    # Create folders
    folders:List[Path]=[
        c.path_embeddings_result_folder,
        c.path_MOVIELENS_folder,
        c.path_IMDB_PLOTSUMMARIES_folder,
        c.path_testing_and_analyze_folder
    ]
    for folder in folders: #if not folder exist create it
        folder.mkdir(parents=True, exist_ok=True) 
        if not folder.is_dir(): 
            raise ValueError("somthing wrong with not folders being created. {folder} was supposed to be an folder")
    
    
    # Make sure the datsets are downloaded before moving forward, give link if not downloaded
    handle_dataset_paths()
    
    # Check to see that all script paths are created
    if not( 
        # script we use to run the system we initiate here
        # c.path_server_script.exists() or c.path_server_script.is_file()    
        
        # script we use to write movie data in the database
        c.path_movie_populate_script.exists()
        or c.path_movie_populate_script.is_file()
        
        # script we use to create the embeddings
        or Path("embeddings.py").exists()   
        or Path("embeddings.py").is_file() 
            
        ):
        raise ValueError()

    # Creates and populates the database
    handle_database()

    handle_embeddings()

    # Create the database for the users and userdata (second.db)
    with get_connection(c.path_user_db) as conn:
        conn.executescript(c.schema_user_db)
    conn.close()


if __name__ == "__main__":
    setup()