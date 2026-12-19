"""
Route sketch for the mobile app.

Every route below returns a hard-coded example of the JSON its screen needs,
so the front end can be built against it before the real logic is wired in.
Search for "TODO" to find what each one should call.

Song ids: use the Spotify track id for Spotify songs and the YouTube video id
for songs that came from a YouTube link or playlist. Today the codebase mixes
three key formats (title_artist_id in DataFromSpotify.json, titleartistduration
in Failed.json, and no key at all for playlist downloads), which will make the
library, retry and match routes hard to join up.
"""
from flask import Blueprint, jsonify, request


api = Blueprint("api", __name__)


@api.get("/health")
def health_check():
    return jsonify({"status": "ok"})


# ---------------------------------------------------------------------------
# Screen 1: Playlists
# ---------------------------------------------------------------------------

@api.get("/spotify/playlists")
def list_spotify_playlists():
    # TODO: spotipy current_user_playlists() + current_user_saved_tracks(),
    # compared against the library to work out downloaded/new counts.
    # Needs the playlist-read-private scope on top of user-library-read.
    return jsonify([
        {"id": "liked", "name": "Liked Songs", "total": 1525, "downloaded": 1511, "new": 14},
        {"id": "37i9dQZF1DXcBWIGoYBM5M", "name": "K-pop rotation", "total": 212, "downloaded": 170, "new": 42},
    ])


@api.post("/spotify/refresh")
def refresh_spotify():
    # TODO: re-pull every playlist's tracks. Slow for 1,500+ songs, so start
    # a job and return its id rather than blocking the request.
    return jsonify({"jobId": "job_refresh_1"}), 202


@api.get("/youtube/playlists")
def list_youtube_playlists():
    # TODO: read from a saved list; Archives/<playlistId>.txt already tells
    # you which videos are done.
    return jsonify([
        {"id": "PL5pxc3TW-DLIXaUJiZr0weQ1H3vJkhpx0", "title": None, "keepSynced": True, "new": 12},
    ])


@api.post("/youtube/playlists")
def add_youtube_playlist():
    body = request.get_json()  # {"url": "...", "keepSynced": true}
    # TODO: parse the list= id, save it.
    return jsonify({"id": "PL5pxc3TW-DLIXaUJiZr0weQ1H3vJkhpx0", "keepSynced": body.get("keepSynced", True)}), 201


@api.delete("/youtube/playlists/<playlist_id>")
def remove_youtube_playlist(playlist_id):
    # TODO: stop syncing. Leave the downloaded files alone.
    return "", 204


# ---------------------------------------------------------------------------
# Screen 2: Review matches
# ---------------------------------------------------------------------------

@api.post("/matches/run")
def run_matching():
    body = request.get_json()  # {"playlistIds": ["liked", "37i9..."]}
    # TODO: YouTubeApiController.find_matching_youtube_links, limited to the
    # new songs in these playlists. Runs as a job.
    return jsonify({"jobId": "job_match_1"}), 202


@api.get("/matches")
def list_matches():
    status = request.args.get("status")  # matched | review | none | (all)
    # TODO: from SongsWithUrls.json. "review" = found a result but it failed
    # the duration or locale check; "none" = no result at all.
    return jsonify({
        "counts": {"all": 61, "matched": 52, "review": 6, "none": 3},
        "items": [
            {
                "id": "spotify_track_id",
                "title": "Bittersweet (feat. LeeHi)",
                "artist": "WONWOO",
                "durationMs": 175000,
                "status": "review",
                "reason": "locale",  # locale | duration
                "candidate": {
                    "videoId": "xxxxxxxxxxx",
                    "title": "WONWOO 'Bittersweet (Japanese ver.)'",
                    "durationMs": 176000,
                },
            },
            {"id": "spotify_track_id_2", "title": "Zombie", "artist": "DAY6",
             "durationMs": 209000, "status": "none", "candidate": None},
        ],
    })


@api.get("/matches/<song_id>/candidates")
def match_candidates(song_id):
    # TODO: Helpers.get_yt_search_results(..., 20) for the "See 20 results" button.
    return jsonify([
        {"videoId": "xxxxxxxxxxx", "title": "...", "durationMs": 176000,
         "durationDeltaMs": 1000, "locale": "JAPANESE"},
    ])


@api.put("/matches/<song_id>")
def set_match(song_id):
    body = request.get_json()  # {"videoId": "..."} or {"url": "https://youtube.com/watch?v=..."}
    # TODO: write into SongsWithUrls.json and mark status matched.
    return jsonify({"id": song_id, "status": "matched", "videoId": "xxxxxxxxxxx"})


# ---------------------------------------------------------------------------
# Screen 3: Add a link
# ---------------------------------------------------------------------------

@api.post("/links/resolve")
def resolve_link():
    body = request.get_json()  # {"url": "..."}
    # TODO: yt_dlp extract_info(url, download=False, process=False) to tell a
    # video from a playlist, then check each id against the archive file.
    return jsonify({
        "kind": "playlist",  # video | playlist
        "id": "PL5pxc3TW-DLIXaUJiZr0weQ1H3vJkhpx0",
        "title": "...",
        "newCount": 12,
        "preview": [
            {"videoId": "xxxxxxxxxxx", "title": "Attention", "artist": "NewJeans"},
        ],
    })


# ---------------------------------------------------------------------------
# Screens 4, 6, 7: Starting and watching downloads
# ---------------------------------------------------------------------------

@api.get("/downloads/summary")
def download_summary():
    # Idle Queue screen.
    # TODO: new counts per source + last run from a run log.
    return jsonify({
        "running": False,
        "totalNew": 73,
        "sources": [
            {"type": "spotify", "id": "37i9dQZF1DXcBWIGoYBM5M", "name": "K-pop rotation", "new": 42},
            {"type": "spotify", "id": "liked", "name": "Liked Songs", "new": 14},
            {"type": "youtube", "id": "PL5pxc3TW-DLIXaUJiZr0weQ1H3vJkhpx0", "name": None, "new": 12},
        ],
        "lastRun": {"finishedAt": "2026-11-01T02:14:00Z", "downloaded": 18, "failed": 1},
        "freeBytes": 13314398618,
    })


@api.post("/downloads")
def start_download():
    body = request.get_json()
    # {
    #   "sources": [{"type": "spotify", "id": "liked"},
    #               {"type": "youtube", "id": "PL5..."},
    #               {"type": "url", "url": "https://youtube.com/watch?v=..."}],
    #   "unsure": "skip" | "closest"
    # }
    # TODO: queue the songs and hand them to one background worker. Only one
    # run at a time: return 409 if a run is already going.
    return jsonify({"runId": "run_1", "queued": 52, "skipped": 9, "estimatedBytes": 272629760}), 202


@api.get("/downloads/queue")
def download_queue():
    # Polled every second or two by the Queue screen. Swap for Server-Sent
    # Events (/downloads/events) later if polling feels laggy.
    # TODO: fill "current" from a yt-dlp progress_hooks callback.
    return jsonify({
        "state": "running",  # running | paused | waiting_for_wifi | idle
        "done": 18,
        "total": 64,
        "current": {
            "id": "spotify_track_id",
            "title": "Human Extinction",
            "artist": "WOODZ",
            "album": "Archive. 1",
            "stage": "downloading",  # downloading | converting | embedding_art
            "bytesDone": 3250585,
            "bytesTotal": 5242880,
        },
        "nextInSeconds": 7,
        "upNext": [{"id": "...", "title": "WAITING", "artist": "WOODZ"}],
        "needsYou": [{"id": "...", "title": "Season of Memories", "artist": "GFRIEND",
                      "error": "Video unavailable"}],
    })


@api.post("/downloads/pause")
def pause_download():
    # TODO: set a flag the worker checks between songs (yt-dlp can't pause mid-file).
    return jsonify({"state": "paused"})


@api.post("/downloads/resume")
def resume_download():
    return jsonify({"state": "running"})


@api.post("/downloads/<song_id>/retry")
def retry_download(song_id):
    body = request.get_json(silent=True) or {}  # optional {"url": "..."} for "Paste new link"
    # TODO: if a url is given, update the match first, then requeue.
    return jsonify({"id": song_id, "queued": True}), 202


# ---------------------------------------------------------------------------
# Screen 5: Library
# ---------------------------------------------------------------------------

@api.get("/library")
def list_library():
    q = request.args.get("q", "")
    source = request.args.get("source")  # e.g. liked, youtube
    no_art = request.args.get("noArt") == "true"
    sort = request.args.get("sort", "title")
    cursor = request.args.get("cursor")
    # TODO: reading tags with mutagen for 1,600 files on every request is too
    # slow. Build an index (SQLite or a JSON file) when a download finishes
    # and query that instead. Today's _get_current_downloaded_songs also only
    # reads .mp3, so the .m4a files from playlist downloads are invisible to it.
    return jsonify({
        "total": 1642,
        "totalBytes": 8482560000,
        "items": [
            {"id": "...", "title": "'Til We Meet Again", "artist": "aespa", "album": "...",
             "format": "mp3", "durationMs": 214000, "hasArt": True, "source": "liked"},
        ],
        "nextCursor": "50",
    })


@api.get("/library/<song_id>/art")
def library_art(song_id):
    # TODO: pull the embedded APIC (mp3) or covr (m4a) image and send_file it.
    return "", 404


@api.delete("/library/<song_id>")
def delete_song(song_id):
    # TODO: delete the file and drop it from the index. Leave it in the archive
    # so the next sync doesn't download it again, or remove it if the user
    # wants it back.
    return "", 204


# ---------------------------------------------------------------------------
# Settings (Wi-Fi only, nightly, format, folder)
# ---------------------------------------------------------------------------

@api.get("/settings")
def get_settings():
    return jsonify({
        "format": "m4a",
        "embedCover": True,
        "wifiOnly": True,
        "nightly": {"enabled": False, "time": "02:00"},
        "musicFolder": "/storage/emulated/0/Music",
    })


@api.patch("/settings")
def update_settings():
    body = request.get_json()
    # TODO: persist. Wi-Fi and the nightly schedule are enforced by the
    # Android side (WorkManager constraints), not by Flask.
    return jsonify(body)
