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


from pathlib import Path
import csv
from typing import *
from shared import (
    Config,
    make_green_terminal,make_yellow_terminal,ask_user_yes_or_no
)

c = Config()

import numpy as np

def select_rows()->Tuple[int,int]:
    """Asks for a start and an end row number. Input: none. Output: tuple (start, end) of ints."""
    a=int(input("write start row number >"))
    b=int(input("write end   row number >"))
    return (a,b)
    
def get_rows_from_csv(start_row:int, 
            end_row  :int, 
            path_csv :Path  ) -> List[List[str]]:
    """Reads rows start_row..end_row-1 of a csv file.
    Input: start_row (int), end_row (int), path_csv (Path). Output: list of rows (list[str])."""
    
    rows: List[List[str]]
    rows=[]
    
    with open(path_csv, "r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        for i, row in enumerate(reader):
            if i < start_row:
                continue
            if i >= end_row:
                break
            rows.append(row)
            
    return rows

def display_selected_rows(a: int, b: int) -> None:
    """Prints every column of rows a..b of the IMDB/TMDB csv with the column names.
    Input: a (int), b (int) row numbers. Output: None."""
    header_rows = get_rows_from_csv(0, 1, c.path_IMDB_PLOTSUMMARIES)
    assert len(header_rows) == 1
    header:List[str] = header_rows[0]

    enum_header:List[str] = [
        "___"+str(i)+"__" 
        for i,_ in enumerate(header,start=1)
    ]

    selected_rows: List[List[str]] = get_rows_from_csv(a,b+1, c.path_IMDB_PLOTSUMMARIES)
    rows: np.ndarray = np.array(selected_rows, dtype=object)

    title_col:np.ndarray = rows[:, 1] 
    assert len(title_col)== b-a +1

    n_rows, n_cols = rows.shape
    for r_i in range(n_rows):

        movie_title:str = title_col[r_i]
        movie_title:str = "\n\n=================== " + str(movie_title) + " ================="
        movie_title:str = make_green_terminal(movie_title)
        print(movie_title)
        print()

        for c_i in range(n_cols):
            
            s_enum_header = enum_header[c_i]
            s_header = header[c_i] if len(header[c_i])>8 else str(header[c_i]+"        ")[0:9]
            s  = ""
            s += make_green_terminal(s_enum_header) + "\t"
            s += make_yellow_terminal(s_header) + "\t"
            s += " : "
            s += str(rows[r_i, c_i])
            print(s)
        

def main():
    """Asks for a row range and prints those rows. Input: none. Output: None."""
    
    a,b=select_rows()
    display_selected_rows(a,b)
    
if __name__=="__main__":
    main()
