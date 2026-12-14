


# Dataset 

plotsummaries:
https://www.kaggle.com/datasets/shubhamchandra235/imdb-and-tmdb-movie-metadata-big-dataset-1m/data
 
movielens dataset:
https://www.kaggle.com/datasets/grouplens/movielens-20m-dataset

The movielens dataset has info of movies and rating data for batch evaluations.



# File tree when setup.py has been executed and server.py is ready to be used
```
Size         Hierarchy
──────────   ─────────
8,59   KB    ├───embeddings.py
393,15 MB    ├───main.db
15,34  KB    ├───movie_populate.py
2,5    KB    ├───README.md
26,02  KB    ├───recommend.py
8,43   KB    ├───setup.py
6,87   KB    ├───shared.py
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
1,53   MB    ├───info_about_project
128,91 KB    │   ├───G04Lab1.pdf
106,8  KB    │   ├───lab1__astah_class0.png
137,28 KB    │   ├───lab1__astah_class1.png
82,52  KB    │   ├───lab1__astah_component.png
112,81 KB    │   ├───lab1__astah_usecase.png
333,72 KB    │   ├───movielens_download_page.png
342,27 KB    │   └───plot_summaries_dataset.png
             │
8,15   KB    ├───testing_and_analyse
4,64   KB    │   ├───view_database.py
3,51   KB    │   └───view_rows__IMDB_TMDB_MOVIES_CSV.py
   

Files    Folders    Total Items    Total Size    
─────    ───────    ───────────    ──────────    
40       8          48             2,26   GB     

```



# How make it work on your system 


## without git application installed
1. Download all the files

2. Download movielens dataset and put the files in data\MOVELENS folder. This is link to where it can be downloaded: https://www.kaggle.com/datasets/grouplens/movielens-20m-dataset

3. Download dataset including movie overview texts and place .csv file in folder data\IMDB_TMDB_PLOT_SUMMARIES. This is link to where it can be downloaded: https://www.kaggle.com/datasets/shubhamchandra235/imdb-and-tmdb-movie-metadata-big-dataset-1m/data

4. Run setup.py

5. Run server.py


## with git installed

1. Open terminal with directory of whre project should be in.

2. Write: "git clone https://github.com/111AntonAxelson111/DVA269_group4_lab2". Now project files should be installed.

3. Download movielens dataset and put the files in data\MOVELENS folder. This is link to where it can be downloaded: https://www.kaggle.com/datasets/grouplens/movielens-20m-dataset 

4. Download dataset including movie overview texts and place .csv file in folder data\IMDB_TMDB_PLOT_SUMMARIES. This is link to where it can be downloaded: https://www.kaggle.com/datasets/shubhamchandra235/imdb-and-tmdb-movie-metadata-big-dataset-1m/data

5. Run setup.py

6. Run server.py



# About the files 


## shared.py
This is a file where we have shared code that is used all over project. We try keeping it not to large.

It has constant values these are put inside Config class. Then there is also few functions. Maybe later there could be other classes thats reused often in multiple files.


## server.py
This file does not currently exist, what it should do is be the main thing that runs the moviemind platform. This file should be able to work instantly after setup.py is run.

## setup.py 
This file is a file where from the minimum configuration should be able to reliably build up the system and make the platform ready to be run. 

## embeddings.py
This is file where we create the embeddings file

We have create_embeddings() that create them and write to disk. This function setup.py should use.

We have other function in file that test that the embeddings work well.

Its recommended to use the computed embeddings if they are working. They take longer time to compute.

## main.db
This file is the sqlite3 database. It should exist after setup.py and it should be the main dataabse for the platform.

## movie_populate.py
This should be a script used by setup.py to parse the dataset files and write the movie data to correctly to database.

## recommend.py
This is new file it is not that clearly it should be like we have it, but its supposed to be a thing server.py uses to get recommendations for the platform users, also probably be used for the recommendastion system.



## folder data
Here we store the datasets.

We store here two dataset that both has imdb id that is used to combine them.

The movielens dataset is the main items we write to database, then the otehr dataset is used to add plot summaries to the movies.


## folder embeddings
Here result of create_embeddings function in embeddings.py will appear. This will have 3 files.

* embeddings_extra_metadata.json
This stores extra info about the embeddings like what model was used and at what time it was created.

* embeddings_movieids.npy  embeddings.npy
This is two numpy array stored as files. Both has same number of rows where position of each row is a movie, embeddings_movieids.npy rows will store movie ids. File embeddings.npy will store a numpy arrey where the rows represent vector form of a plot summary.

## folder info_about_project
This just store aditional info about project

## testing_and_analyse 
Here we can store files thats used to analyse and test modules and things used in the platform. Things like thesting how diffrent modules behave , if they work properly. Also things like viewing things about the database.