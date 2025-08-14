from imdb import Cinemagoer
import json

# Sample input dictionary
movie_dict = {
    "movies": [
    "Donnie Darko",
    "Sin City",
    "Kick-Ass",
    "Schindler's List",
    "Batman Begins",
    "Spider-Man 3",
    "Rocky",
    "Spider-Man",
    "Spider-Man 2",
    "The Dark Knight Trilogy",
    "Saturday Night Fever",
    "Fear and Loathing in Las Vegas",
    "Shaun of the Dead",
    "Alice through the Looking Glass",
    "The Summit",
    "School of Rock",
    "Slumdog Millionaire",
    "Monster House",
    "A Series of Unfortunate Events",
    "Basic Instinct",
    "8 Mile",
    "8 Mile",
    "Braveheart",
    "The Exorcist",
    "Apollo 13",
    "Catch me if you can",
    "Gangs of New York",
    "Django Unchained",
    "Reservoir Dogs",
    "Kill Bill",
    "Kill Bill",
    "Kill Bill: Volume 2",
    "I, Robot",
    "I Am Legend",
    "Hitch",
    "The Deer Hunter",
    "Raging Bull",
    "Goodfellas",
    "Austin Powers: Goldmember",
    "The Pianist",
    "The Notebook",
    "About Time",
    "The Wind That Shakes the Barley",
    "Mad Max",
    "Star Wars: Revenge of the Sith",
    "Star Wars Trilogy",
    "Saving Private Ryan",
    "Planet Earth",
    "The Blue Planet",
    "Fantastic Mr.Fox",
    "Team America: World Police",
    "Birdman (The Unexpected Virtue of Ignorance)",
    "Children of Men",
    "True Romance",
    "Will Smith I, Robot",
    "Toy Story",
    "I Am Legend",
    "Hitch",
    "The Deer Hunter",
    "Raging Bull",
    "Goodfellas",
    "True Grit",
    "Scarface",
    "The Godfather",
    "The Godfather: Part II",
    "The Godfather: Part III",
    "Back to the Future",
    "Back to the Future Part II",
    "Back to the Future Part III",
    "The Simpsons Movie",
    "The Simpsons Season 1",
    "Sin City",
    "Kick-Ass",
    "Batman Begins",
    "Spider-Man 3",
    "Spider-Man 2",
    "Spider-Man",
    "The Lord of the Rings: The Fellowship of the Ring",
    "The Lord of the Rings: The Two Towers",
    "The Lord of the Rings: The Return of the King",
    "The Matrix Reloaded",
    "The Matrix Revolutions",
    "The Matrix",
    "Django Unchained",
    "Reservoir Dogs",
    "Kill Bill: Volume 1",
    "Kill Bill: Volume 2",
    "Apollo 13",
    "Gangs of New York",
    "Inception",
    "Band of Brothers",
    "The Dark Knight Trilogy",
    "Planet Earth",
    "Planet Earth",
    "Scrubs: The Complete First Series",
    "Scrubs: The Complete Fourth Series",
    "Scrubs: The Complete Fifth Series",
    "Scrubs: The Complete Sixth Series",
    "Scrubs: The Complete Seventh Series",
    "Sex and the City: The Essential Collection",
    "Audrey Hepburn Collection",
    "Rocky",
    "Rocky II",
    "Rocky III",
    "Rocky IV",
    "Rocky V",
    "Rocky Balboa"
    ]
}

# IMDbPY instance
ia = Cinemagoer()

movie_data_list = []

for title in movie_dict["movies"]:
    search_results = ia.search_movie(title)
    if not search_results:
        print(f"Movie not found: {title}")
        continue

    movie = ia.get_movie(search_results[0].movieID)

    # Extract as much metadata as possible
    metadata = {
        "title": movie.get('title'),
        "year": movie.get('year'),
        "kind": movie.get('kind'),
        "rating": movie.get('rating'),
        "votes": movie.get('votes'),
        "genres": movie.get('genres'),
        "directors": [person['name'] for person in movie.get('directors', [])],
        "cast": [person['name'] for person in movie.get('cast', [])[:5]],  # Top 5 cast
        "plot": movie.get('plot', [None])[0],
        "runtime": movie.get('runtime'),
        "languages": movie.get('languages'),
        "countries": movie.get('countries'),
        "cover url": movie.get('cover url')
    }

    movie_data_list.append(metadata)

# Save to JSON file
with open("./outputs/movies_metadata.json", "w", encoding="utf-8") as f:
    json.dump(movie_data_list, f, indent=4, ensure_ascii=False)

print("Metadata saved to movies_metadata.json")
