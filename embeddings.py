import json
import os
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

from typing import List,Tuple,Dict
import time
import os


from shared import Config,ask_user_yes_or_no
c = Config()


import numpy as np
from fastembed import TextEmbedding



time_start= time.time()



MAX_WORDS       = 300     
MOVIE_TABLE     = "MovieLensMovie"
MOVIE_ID_COLUMN = "movieLensMovieID"
PLOT_COLUMN     = "plotSummary"


def embedd(
    texts: List[str],
    model: TextEmbedding 
    )->np.ndarray:
    
    if isinstance(texts,str):
        raise TypeError("if you have one text then make it a list of len 1")
    if not isinstance(texts,list):
        raise TypeError()
    if texts==[]:
        raise ValueError()
    
    #check the model
    if not isinstance(model,TextEmbedding):
        raise TypeError()


    #we do this to not get errors in embedding process
    # also to be able to see progress
    batchsize = 500
    batches = []
    batch   = []

    for text in texts:
        batch.append(text)
        if len(batch) == batchsize:
            batches.append(batch)
            batch = [] #reset batch
    if not( batch==[] ):
        batches.append(batch) 
    
    ## 
    # Now what we do is that we embedd the batches
    # we do it by embedding batch then creating new
    # numpy array like: new array = old array + batch array
    # then returning it, this to not have it fail later after loop.
    #
    embeddings = None
    for i,batch in enumerate(batches):
        batch_embeddings = np.asarray(
            list(model.embed(batch)),
            dtype=np.float32
        )
        print(f"progress: [ {i} / {len(batches)} ] {round(time.time()-time_start)} seconds ")
        if embeddings is None:
            embeddings = batch_embeddings
        else:
            embeddings = np.concatenate(
                (embeddings, batch_embeddings),
                axis=0
            )
        
        assert embeddings.ndim==2
    
    return embeddings
    
    

    



def _split_plots(movies: list[tuple[int,str]]) -> list[tuple[int,str]]:

    out: list[tuple[int, str]] = []
    
    for movie_id, plot in movies:
        words = plot.split()
        if len(words) <= MAX_WORDS:
            out.append((movie_id, plot))
        else:
            out.append((movie_id, " ".join(words[:MAX_WORDS])))
            out.append((movie_id, " ".join(words[-MAX_WORDS:])))
            
    return out



def _load_movies(path_db) -> list[tuple[str, str]]:
    """Return (movie_id, plot_summary) for every movie with a non-empty plot."""
    sql = (
        f'SELECT "{MOVIE_ID_COLUMN}", "{PLOT_COLUMN}" FROM "{MOVIE_TABLE}" '
        f'WHERE "{PLOT_COLUMN}" IS NOT NULL AND TRIM("{PLOT_COLUMN}") <> \'\' '
        f'ORDER BY "{MOVIE_ID_COLUMN}"'
    )
    con = sqlite3.connect(str(path_db))
    try:
        rows = con.execute(sql).fetchall()
    finally:
        con.close()
        
    out: List[Tuple[str,str]] =  [
        (str(mid), str(plot).strip()) for mid, plot in rows
    ]
        
    return out



def create_embeddings() -> None:

    #paths
    path_db = c.path_main_db
    path_embeddings = c.path_embeddings
    path_embeddings_movie_ids = c.path_embeddings_movieids
    path_embeddings_metadata = c.path_embeddings_extra_metadata

    if (
        path_embeddings.exists() 
        or path_embeddings_metadata.exists()
        or path_embeddings_movie_ids.exists()
        or path_embeddings_metadata.exists()
    ):
        raise ValueError()
    
    
    model_name= c.embedding_model_name
    model = TextEmbedding(model_name)
    
    rows = _load_movies(path_db)
    rows = _split_plots(rows)
    assert len(rows)>1
    
    rows = np.array(rows,dtype=object)
    movie_ids   = list(rows[:,0])
    movie_plots = list(rows[:,1])
    
    for plot in movie_plots:
        assert isinstance(plot,str)
    
    print("start embedding now")
    embedded_plots = embedd(movie_plots,model)
    assert isinstance(embedded_plots,np.ndarray)
    
    print(len(embedded_plots)==len(movie_ids))
    
    
    #after we convert to 
    movie_ids = np.array(movie_ids, dtype=np.str_)

    
    # now write to disk
    
    #create folder we store embeddings in
    embeddings_folder:Path= c.path_embeddings_result_folder
    embeddings_folder.mkdir(parents=True, exist_ok=True) #create the folder if not exist
    if not embeddings_folder.is_dir(): raise ValueError()
    
    np.save(path_embeddings, embedded_plots,allow_pickle=False)
    np.save(path_embeddings_movie_ids,movie_ids,allow_pickle=False)
    
    metadata = {
    "model_name": model_name,
    "shape": list(embedded_plots.shape),
    "updated_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    
    with path_embeddings_metadata.open("w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False)
    
    
    

def retrieve_movies(
    query: str,
    top_k: int = 10
    ) -> list[tuple[str,float]]:

    path_embeddings = c.path_embeddings
    path_embeddings_movie_ids = c.path_embeddings_movieids

    model_name= c.embedding_model_name
    model = TextEmbedding(model_name)


    
    embeddings = np.load(path_embeddings)
    movie_ids = np.load(path_embeddings_movie_ids)
    assert len(embeddings) == len(movie_ids)

    query_embedded= embedd([query],model) #returns 2d array with len 1
    assert len(query_embedded)==1
    assert isinstance(query_embedded,np.ndarray)
    
    query_embedded= query_embedded[0]
    
    
    #has values in -1 to 1
    similarities:np.ndarray = embeddings @ query_embedded
    assert len(similarities) == len(movie_ids)
    
    
    sorted_index_arr = np.argsort(similarities)
    
    # get top_k indexes pointing to largest values in similarities
    # reverse order of the top_k elements to get best results first
    top_k_idx_arr = np.argsort(similarities)[-top_k:][::-1] 
    
    # check that it has correct len
    assert len(top_k_idx_arr)==top_k
    
    # create pairs for the output
    pairs = [
        (str(movie_ids[idx]), float(similarities[idx]))
        for idx in top_k_idx_arr
    ]

    return pairs
   





_saved = {}  # embeddings loaded once by similar_to_movies

def similar_to_movies(movie_ids, top_k=10, exclude=()):
    """Finds the movies whose plots are closest in meaning to the plots of the given movies,
    using the saved embeddings only (no model), so it is fast enough for the home feed.
    Input: movie_ids (list[int]), top_k (int), exclude (iterable of movie ids to leave out).
    Output: list[int] of up to top_k movie ids, most similar first; empty if no movie has a plot."""
    if not _saved:
        _saved["vectors"] = np.load(c.path_embeddings)
        _saved["ids"] = np.load(c.path_embeddings_movieids).astype(int)
    vectors, ids = _saved["vectors"], _saved["ids"]
    mask = np.isin(ids, list(movie_ids))
    if not mask.any():
        return []
    skip = set(exclude) | set(movie_ids)
    ranked = ids[np.argsort(-(vectors @ vectors[mask].mean(axis=0)))]
    return list(dict.fromkeys(int(m) for m in ranked if m not in skip))[:top_k]



if __name__ == "__main__":

    #create embeddings if they do not exist
    path_embeddings = c.path_embeddings
    path_embeddings_movie_ids = c.path_embeddings_movieids
    path_embeddings_metadata = c.path_embeddings_extra_metadata

    if not(
        path_embeddings.exists() 
        and path_embeddings_movie_ids.exists()
        and path_embeddings_metadata.exists()
    ):
        create_embeddings()
    
    
    hunger_games__query = "In a dystopian future, the totalitarian nation of Panem is divided into 12 districts and the Capitol. Each year two young representatives from each district are selected by lottery to participate in The Hunger Games. Part entertainment, part brutal retribution for a past rebellion, the televised games are broadcast throughout Panem. The 24 participants are forced to eliminate their competitors while the citizens of Panem are required to watch. When 16-year-old Katniss' young sister, Prim, is selected as District 12's female representative, Katniss volunteers to take her place. She and her male counterpart, Peeta, are pitted against bigger, stronger representatives, some of whom have trained for this their whole lives."
    
    pairs__movieId_similarity:List[Tuple[str,float]]
    pairs__movieId_similarity= retrieve_movies(
        hunger_games__query,
        top_k=100
    )
    
    conn = sqlite3.connect(str(c.path_main_db))
    i=0
    try:
        for movie_id,_ in pairs__movieId_similarity:
            i+=1
            row = conn.execute(
                "SELECT title FROM MovieLensMovie WHERE movieLensMovieID = ?",
                (movie_id,)
            ).fetchone()
            
            if row:
                print(f"{i}  {row[0]} ")
    finally:
        conn.close()
