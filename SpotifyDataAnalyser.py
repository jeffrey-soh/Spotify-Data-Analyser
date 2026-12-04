# To-do:
    # Add Overview Option (shows number of artists played, total time played, etc)
    # Need to change it so that the primary key is the song id rather than song name
    # Add Album option
    # Add ability to search
    # Test with pycodestyle/mypy
# https://docs.python.org/3/howto/sorting.html
# https://www.w3schools.com/python/python_lists_methods.asp

# Libraries
import tkinter
from tkinter import filedialog
import json
import datetime
import os
from enum import Enum
import sys
from typing import Optional

# Global Variables
files_used: list[str] = []
songs: list[SongData] = []
artists: list[ArtistData] = []
current_menu: MenuState
current_time_period: TimePeriodState
current_sort_by: SortByState

class SongData:
    song_name: str
    artist_name: str
    time_played: int
    number_of_streams: int

class ArtistData:
    artist_name: str
    time_played: int
    number_of_streams: int

class MenuState(Enum):
    songs_menu = 1
    artists_menu = 2

class TimePeriodState(Enum):
    current_month = 1
    previous_month = 2
    last_30_days = 3
    last_90_days = 4
    last_180_days = 5
    since_last_year = 6
    lifetime = 7
    custom_date = 8

class SortByState(Enum):
    track_alphabetical = 1
    artist_alphabetical = 2
    most_streams = 3
    highest_time_played = 4

# Menu Subroutines
def open_files() -> None:
    """Opens an OS Dialog box, where the user selects the JSON files that contain their Spotify Listening History."""
    root = tkinter.Tk()
    root.withdraw()

    # Open file picker for multiple JSON files
    file_paths = filedialog.askopenfilenames(
        title="Select Spotify Extended Streaming History files",
        initialdir=os.path.expanduser("~/Downloads"),
        filetypes=[("JSON files", "*.json")]
    )

    if file_paths:
        for file_path in file_paths:
            files_used.append(file_path)
    else:
        print("No files selected.")
        sys.exit()

def sorting_options() -> str:
    """Logic for determining if the users input for the Sorting Options menu is valid."""
    user_input: str = ""
    display_sorting_options()
    while True:
        try: 
            user_input = input("Enter number (listed on the side): ")
            if (user_input.lower() in ["1", "2", "stop"]):
                if (user_input.lower() == "stop"):
                    sys.exit()
                else:  
                    return user_input
            else:
                raise ValueError
        except ValueError:
            print("Invalid Input. Please Try Again.")
            display_sorting_options()

def display_sorting_options() -> None:
    """Displays the Sorting Options menu."""
    print("")
    print("---------------------------------------")
    print("Would you like to sort by: ")
    print("1) Top Songs")
    print("2) Top Artists")
    print("")
    print("Enter 'stop' to exit.")
    print("---------------------------------------")
    print("")

def time_period_options() -> str:
    """Logic for determining if the users input for the Time Period menu is valid.
    
    :return user_input: The validated input from the user."""
    global current_menu
    current_option: str
    other_option: str

    def DetectOptions() -> tuple[str, str]:
        """Defines the currently selected menu and the other menu as variables.
        
        :return tuple[str, str]: Returns a tuple containing the current_option and other_option."""
        current_option = current_menu.name.removesuffix("Menu")
        if (current_option == "Songs"):
            other_option = "Artists"
            return current_option, other_option
        else:
            other_option = "Songs"
            return current_option, other_option

    while True:
        current_option, other_option = DetectOptions()
        display_time_period_options(current_option=current_option, other_option=other_option)
        try:
            print("")
            user_input = input("Enter number (listed on the side): ")
            print("")
            if (user_input.lower() in ["1", "2", "3", "4", "5", "6", "7", "8", "stop", "songs", "artists"]):
                if (user_input.lower() == "stop"):
                    sys.exit()
                elif (user_input.lower() == "songs"):
                    current_menu = MenuState.songs_menu
                elif (user_input.lower() == "artists"):
                    current_menu = MenuState.artists_menu
                else:  
                    return user_input
            else:
                raise ValueError
        except ValueError:
            print("Invalid Input. Please Try Again.")

def display_time_period_options(current_option: str, other_option: str) -> None:
    """Displays the Time Period Options menu.

    :param current_option: The name of the currently selected menu.
    :param other_option: The name of the other menu."""
    print("---------------------------------------")
    print(f"Top {current_option}")
    print("What time period do you want to display? ")
    print("")
    print("1) Current Month")
    print("2) Previous Month")
    print("3) Last 30 Days")
    print("4) Last 90 Days")
    print("5) Last 180 Days")
    print("6) Since Last Year")
    print("7) Lifetime")
    print("8) Custom Date to Current Date")
    print("")
    print(f"Enter '{other_option.lower()}' to switch to Top {other_option}.")
    print("Enter 'stop' to exit.")
    print("---------------------------------------")

def sort_by_options() -> str:
    """Logic for determining if the users input for the Sort By menu is valid, based on selected menu."""
    if (current_menu == MenuState.songs_menu):
        while True:
            display_sort_by_options()
            try:
                print("")
                user_input = input("Enter number (listed on the side): ")
                print("")
                if (user_input.lower() in ["1", "2", "3", "4"]):
                    return user_input
                else:
                    raise ValueError
            except ValueError:
                print("Invalid Input. Please Try Again.")
    else:
        while True:
            try:
                display_sort_by_options()
                print("")
                user_input = input("Enter number (listed on the side): ")
                print("")
                if (user_input.lower() in ["1", "2", "3"]):
                    return int(user_input) + 1 # Since first option removed, need to add 1 to ensure compatibility with Enum
                else:
                    raise
            except ValueError:
                print("Invalid Input. Please Try Again.")

def display_sort_by_options() -> None:
    """Displays the Sort By Options menu."""
    print("---------------------------------------")
    print("How do you want the data to be sorted by?")
    print("")

    if (current_menu == MenuState.songs_menu):
        print("1) Alphabetically (Track Name)")
        print("2) Alphabetically (Artist Name)")
        print("3) Most Times Played")
        print("4) Highest Total Time Played")
    else:
        print("1) Alphabetically (Artist Name)")
        print("2) Most Times Played")
        print("3) Highest Total Time Played")

    print("---------------------------------------")
    print("")

# Sorting Algorithms
# Change this to check based on the track uri vs the name
def check_for_existing_song(name: str) -> tuple[bool, int]:
    """Checks the songs list to see if a song already exists in the list.
    
    :param name: The name of the song to be searched for.
    :return tuple[bool, int]: A tuple containing a boolean which is true if a
    song already exists, and an integer that contains the index of the location of the song (default: -1)."""
    for index in range(len(songs)):
        if (songs[index].song_name == name):
            return True, index
    return False, -1

def check_for_existing_artist(name: str) -> tuple[bool, int]:
    """Checks the artists list to see if an artist already exists in the list.
        
        :param name: The name of the artist to be searched for.
        :return tuple[bool, int]: A tuple containing a boolean which is true if an
        artist already exists, and an integer that contains the index of the location of the artist (default: -1)."""
    for index in range(len(artists)):
        if (artists[index].artist_name == name):
            return True, index
    return False, -1

def analyse_songs(exists: bool, location: int, parsed_file: json.__file__, index: int) -> None:
    """Updates the Song entry.

    :param exists: A boolean that determines if the song entry already exists in the songs list.
    :param location: The location of the song entry in the songs list.
    :param parsed_file: The JSON parsed file that contains the new data to use.
    :param index: The index of the song in the JSON file."""
    if (exists == True):
        # Update number of streams
        # Update time played
        songs[location].time_played += parsed_file[index]["ms_played"]
        songs[location].number_of_streams += 1
    else:
        song_entry = SongData()
        song_entry.song_name = parsed_file[index]["master_metadata_track_name"]
        song_entry.artist_name = parsed_file[index]["master_metadata_album_artist_name"]
        song_entry.time_played = parsed_file[index]["ms_played"]
        song_entry.number_of_streams = 1

        songs.append(song_entry)

def analyse_artists(exists: bool, location: int, parsed_file: json.__file__, index: int) -> None:
    """Updates the Artist entry.
    
    :param exists: A boolean that determines if the artist entry already exists in the artists list.
    :param location: The location of the artist entry in the artists list.
    :param parsed_file: The JSON parsed file that contains the new data to use.
    :param index: The index of the song in the JSON file."""
    if (exists == True):
        # Update number of streams
        # Update time played
        artists[location].time_played += parsed_file[index]["ms_played"]
        artists[location].number_of_streams += 1
    else:
        artist_entry = SongData()
        artist_entry.artist_name = parsed_file[index]["master_metadata_album_artist_name"]
        artist_entry.time_played = parsed_file[index]["ms_played"]
        artist_entry.number_of_streams = 1
        artists.append(artist_entry)

def sort_lifetime() -> None:
    """Sorts songs/artists from every inputted file."""
    if current_menu == MenuState.songs_menu:
        for file_name in files_used:
            with open(file_name, "r") as file:
                parsed_file = json.load(file)
                for index in range(len(parsed_file)):
                    track_name = parsed_file[index]["master_metadata_track_name"]
                    exists, location = check_for_existing_song(track_name)

                    analyse_songs(exists, location, parsed_file, index)
    else:
        for file_name in files_used:
            with open(file_name, "r") as file:
                parsed_file = json.load(file)
                for index in range(len(parsed_file)):
                    artist_name = parsed_file[index]["master_metadata_album_artist_name"]
                    exists, location = check_for_existing_artist(artist_name)

                    analyse_artists(exists, location, parsed_file, index)

def sort_current_month() -> None:
    """Sorts songs/artists from the current month."""
    current_month = datetime.datetime.now().strftime("%m") # Returns the month as a number between 01-12.
    current_year = datetime.datetime.now().strftime("%Y") # Returns the year as a number.

    if current_menu == MenuState.songs_menu:
        for file_name in files_used:
            with open(file_name, "r") as file:
                parsed_file = json.load(file)
                locations = []

                # Find all of the valid songs where their play date was within the current month.
                for pointer in range(len(parsed_file)):
                    song_month = parsed_file[pointer]["ts"][5:7]
                    song_year = parsed_file[pointer]["ts"][0:4]

                    if current_month == song_month and current_year == song_year:
                        locations.append(pointer)

                for index in locations:
                    track_name = parsed_file[index]["master_metadata_track_name"]
                    exists, location = check_for_existing_song(track_name)

                    analyse_songs(exists, location, parsed_file, index)
    else:
        for file_name in files_used:
            with open(file_name, "r") as file:
                parsed_file = json.load(file)
                locations = []

                # Find all of the valid songs where their play date was within the current month.
                for pointer in range(len(parsed_file)):
                    song_month = parsed_file[pointer]["ts"][5:7]
                    song_year = parsed_file[pointer]["ts"][0:4]

                    if current_month == song_month and current_year == song_year:
                        locations.append(pointer)

                for index in locations:
                    artist_name = parsed_file[index]["master_metadata_album_artist_name"]
                    exists, location = check_for_existing_artist(artist_name)

                    analyse_artists(exists, location, parsed_file, index)

def sort_previous_month() -> None:
    """Sorts songs/artists from the previous month."""
    current_month = datetime.datetime.now().month # Returns the month as a number between 1-12.
    current_year = datetime.datetime.now().strftime("%Y") # Returns the year as a number.

    # Previous Month Formatting
    # If the previous_month (current_month - 1) goes below 1:
    #   subtract 1 from the year
    #   add 12 to previous_month

    if (current_month - 1) < 1:
        current_year -= 1
        previous_month = current_month + 11
    else:
        previous_month = current_month - 1

    if (previous_month in range(0, 10)):
        previous_month = f"0{previous_month}"

    if current_menu == MenuState.songs_menu:
        for file_name in files_used:
            with open(file_name, "r") as file:
                parsed_file = json.load(file)
                locations = []

                # Find all of the valid songs where their play date was within the current month.
                for pointer in range(len(parsed_file)):
                    song_month = parsed_file[pointer]["ts"][5:7]
                    song_year = parsed_file[pointer]["ts"][0:4]

                    if previous_month == song_month and current_year == song_year:
                        locations.append(pointer)

                for index in locations:
                    track_name = parsed_file[index]["master_metadata_track_name"]
                    exists, location = check_for_existing_song(track_name)

                    analyse_songs(exists, location, parsed_file, index)
    else:
        for file_name in files_used:
            with open(file_name, "r") as file:
                parsed_file = json.load(file)
                locations = []

                # Find all of the valid songs where their play date was within the current month.
                for pointer in range(len(parsed_file)):
                    song_month = parsed_file[pointer]["ts"][5:7]
                    song_year = parsed_file[pointer]["ts"][0:4]

                    if current_month == song_month and current_year == song_year:
                        locations.append(pointer)

                for index in locations:
                    artist_name = parsed_file[index]["master_metadata_album_artist_name"]
                    exists, location = check_for_existing_artist(artist_name)

                    analyse_artists(exists, location, parsed_file, index)

def sort_last_days(number_of_days: int) -> None:
    """Sorts songs/artists between the current date and the date <i>n</i> days ago.
    
    :param number_of_days: Songs selected between now and number_of_days days ago."""
    current_date = datetime.date.today()
    end_date = current_date - datetime.timedelta(days = number_of_days)

    if current_menu == MenuState.songs_menu:
        for file_name in files_used:
            with open(file_name, "r") as file:
                parsed_file = json.load(file)
                locations = []

                # Find all of the valid songs where their play date was within the range.
                for pointer in range(len(parsed_file)):
                    song_date = parsed_file[pointer]["ts"][0:10]
                    song_date = datetime.date.strptime(song_date, "%Y-%m-%d")

                    if (end_date <= song_date <= current_date):
                        locations.append(pointer)

                for index in locations:
                    track_name = parsed_file[index]["master_metadata_track_name"]
                    exists, location = check_for_existing_song(track_name)

                    analyse_songs(exists, location, parsed_file, index)
    else:
        for file_name in files_used:
            with open(file_name, "r") as file:
                parsed_file = json.load(file)
                locations = []

                # Find all of the valid songs where their play date was within the range.
                for pointer in range(len(parsed_file)):
                    song_date = parsed_file[pointer]["ts"][0:10]
                    song_date = datetime.date.strptime(song_date, "%Y-%m-%d")

                    if (end_date <= song_date <= current_date):
                        locations.append(pointer)

                for index in locations:
                    artist_name = parsed_file[index]["master_metadata_album_artist_name"]
                    exists, location = check_for_existing_artist(artist_name)

                    analyse_artists(exists, location, parsed_file, index)

def sort_since_last_year() -> None:
    """Sorts songs/artists between the current date and the date exactly one year ago."""
    current_month = datetime.datetime.now().month # Returns the month as a number between 1-12.
    current_year = datetime.datetime.now().strftime("%Y") # Returns the year as a number.

    current_date = datetime.date.today()
    end_date = current_date - datetime.timedelta(year = 1)

    if current_menu == MenuState.songs_menu:
        for file_name in files_used:
            with open(file_name, "r") as file:
                parsed_file = json.load(file)
                locations = []

                # Find all of the valid songs where their play date was within the last year.
                for pointer in range(len(parsed_file)):
                    song_date = parsed_file[pointer]["ts"][0:10]
                    song_date = datetime.date.strptime(song_date, "%Y-%m-%d")

                    if (end_date <= song_date <= current_date):
                        locations.append(pointer)

                for index in locations:
                    track_name = parsed_file[index]["master_metadata_track_name"]
                    exists, location = check_for_existing_song(track_name)

                    analyse_songs(exists, location, parsed_file, index)
    else:
        for file_name in files_used:
            with open(file_name, "r") as file:
                parsed_file = json.load(file)
                locations = []

                # Find all of the valid songs where their play date was within the last year.
                for pointer in range(len(parsed_file)):
                    song_date = parsed_file[pointer]["ts"][0:10]
                    song_date = datetime.date.strptime(song_date, "%Y-%m-%d")

                    if (end_date <= song_date <= current_date):
                        locations.append(pointer)

                for index in locations:
                    artist_name = parsed_file[index]["master_metadata_album_artist_name"]
                    exists, location = check_for_existing_artist(artist_name)

                    analyse_artists(exists, location, parsed_file, index)

def sort_custom_date() -> None:
    """Sorts songs/artists between the current date and the date exactly one year ago."""

    start_date: datetime.datetime
    end_date: datetime.datetime
    valid_dates: bool = False

    while valid_dates is False:
        start_date_input = input("Enter the start date (in the form YYYY-MM-DD): ")
        end_date_input = input("Enter the end date (in the form YYYY-MM-DD): ")
        
        try:
            start_date = datetime.datetime.strptime(start_date_input, "%Y-%m-%d")
            end_date = datetime.datetime.strptime(end_date_input, "%Y-%m-%d")

            if start_date < end_date:
                valid_dates = True
            else:
                print("The end date must be larger than the start date.")
        except:
            print("Dates are invalid.")
            print()

    if current_menu == MenuState.songs_menu:
        for file_name in files_used:
            with open(file_name, "r") as file:
                parsed_file = json.load(file)
                locations = []

                # Find all of the valid songs where their play date is within the range.
                for pointer in range(len(parsed_file)):
                    song_date = parsed_file[pointer]["ts"][0:10]
                    song_date = datetime.datetime.strptime(song_date, "%Y-%m-%d")

                    if (start_date <= song_date <= end_date):
                        locations.append(pointer)


                for index in locations:
                    track_name = parsed_file[index]["master_metadata_track_name"]
                    exists, location = check_for_existing_song(track_name)

                    analyse_songs(exists, location, parsed_file, index)

    else:
        for file_name in files_used:
            with open(file_name, "r", encoding="utf-8") as file:
                parsed_file = json.load(file)
                locations = []

                # Find all of the valid songs where their play date is within the range.
                for pointer in range(len(parsed_file)):
                    song_date = parsed_file[pointer]["ts"][0:10]
                    song_date = datetime.datetime.strptime(song_date, "%Y-%m-%d")

                    if (start_date <= song_date <= end_date):
                        locations.append(pointer)

                for index in locations:
                    artist_name = parsed_file[index]["master_metadata_album_artist_name"]
                    exists, location = check_for_existing_artist(artist_name)

                    analyse_artists(exists, location, parsed_file, index)

# Validation
def check_json_files() -> bool:
    """A function that checks that all inputted JSON files are of Spotify Data format."""
    required_variables = {
        "ts",
        "platform",
        "ms_played",
        "conn_country",
        "ip_addr",
        "master_metadata_track_name",
        "master_metadata_album_artist_name",
        "master_metadata_album_album_name",
        "spotify_track_uri",
        "episode_name",
        "episode_show_name",
        "spotify_episode_uri",
        "audiobook_title",
        "audiobook_uri",
        "audiobook_chapter_uri",
        "audiobook_chapter_title",
        "reason_start",
        "reason_end",
        "shuffle",
        "skipped",
        "offline",
        "offline_timestamp",
        "incognito_mode"
    }

    # Check through each file and it's data to ensure that format is correct.
    for file_name in files_used:
        with open(file_name, "r") as file:
            try:
                parsed_file = json.load(file)

                for i, item in enumerate(parsed_file):
                    missing = required_variables - item.keys()
                    if missing:
                        raise ValueError("Error: JSON file is not a Spotify Data file.")
            except ValueError as e:
                print(e)
                return False

    return True


# Main Program
def main():
    global current_menu
    global current_time_period
    global current_sort_by

    while True:
        open_files()
        if (check_json_files() is False):
            open_files()
        else:
            break

    current_menu = MenuState(int(sorting_options()))
    current_time_period = TimePeriodState(int(time_period_options()))
    current_sort_by = SortByState(int(sort_by_options()))

    if (current_time_period == TimePeriodState.current_month):
        sort_current_month()
    elif (current_time_period == TimePeriodState.previous_month):
        sort_previous_month()
    elif (current_time_period == TimePeriodState.last_30_days):
        sort_last_days(30)
    elif (current_time_period == TimePeriodState.last_90_days):
        sort_last_days(90)
    elif (current_time_period == TimePeriodState.last_180_days):
        sort_last_days(180)
    elif (current_time_period == TimePeriodState.since_last_year):
        sort_since_last_year()
    elif (current_time_period == TimePeriodState.lifetime):
        sort_lifetime()
    elif (current_time_period == TimePeriodState.custom_date):
        sort_custom_date()

    output_songs()

# Testing Subroutines
def search_for_song(name):
    global songs
    for x in range(len(songs)):
        if songs[x].song_name == name:
            index = x
            break

    entry = songs[index]
    print(f"Song Name: {entry.song_name}")
    print(f"Artist Name: {entry.artist_name}")
    print(f"Time Played: {entry.time_played}")
    print(f"Streams: {entry.number_of_streams}")
    print("")

def output_songs():
    global songs
    for entry in songs:
        print(f"Song Name: {entry.song_name}")
        print(f"Artist Name: {entry.artist_name}")
        print(f"Time Played: {entry.time_played}")
        print(f"Streams: {entry.number_of_streams}")
        print("")

def output_selected_options():
    global current_menu
    global current_time_period
    global current_sort_by

    print(current_menu)
    print(current_time_period)
    print(current_sort_by)



if __name__ == "__main__":
    main()