# Spotify Data Analyser
## Introduction
This tool aims to provide a way to analyse Spotify Listening History to view statistics on top songs/artists over a given time period.

Designed to be easy to use and read.
## Usage
1. Download the source code, including the `SpotifyDataAnalyser.py` Python script.
2. Navigate to the script in the terminal, using `cd` to enter the file space where the script is stored.
3. Run the script using `python(3) ./SpotifyDataAnalyser.py`.
4. Follow the instructions.

## How it Works
This program takes in the Extended Streaming History Data files that Spotify provides (as a `JSON`).

Then it analyses data about each song depending on the time period given, giving insights on time played and number of streams.

## Getting the Spotify Listening History data
1. Navigate to the [Spotify Account Page](https://www.spotify.com/account/overview).
2. Scroll to `Account Privacy`.
3. Scroll down to `Download your data`.
4. Select **only** `Extended streaming history`.
5. Press the `Request Data` button.
6. The data will be sent by email within *30* days.
