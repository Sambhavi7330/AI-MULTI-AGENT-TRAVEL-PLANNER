from googleapiclient.discovery import build


import requests
import os


class VideoAgent:
    def __init__(self):
        self.api_key = os.getenv("YOUTUBE_API_KEY")

    def fetch_video(self, place: str):

        url = "https://www.googleapis.com/youtube/v3/search"

        params = {
            "part": "snippet",
            "q": f"{place} travel vlog shorts",
            "type": "video",
            "maxResults": 3,
            "key": self.api_key
        }

        response = requests.get(url, params=params)
        data = response.json()

        videos = []

        for item in data.get("items", []):
            video_id = item["id"]["videoId"]
            title = item["snippet"]["title"]

            videos.append({
                "title": title,
                "url": f"https://www.youtube.com/watch?v={video_id}"
            })

        return videos