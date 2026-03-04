import torch
import clip
from PIL import Image


class MultimodalAgent:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model, self.preprocess = clip.load("ViT-B/32", device=self.device)

        self.labels = [
            "beach",
            "mountain",
            "heritage monument",
            "temple",
            "cityscape",
            "nature landscape",
            "snow destination"
        ]

        self.destination_map = {
            "beach": "Goa",
            "mountain": "Manali",
            "heritage monument": "Agra",
            "temple": "Varanasi",
            "cityscape": "Mumbai",
            "nature landscape": "Munnar",
            "snow destination": "Kashmir"
        }

        self.text_tokens = clip.tokenize(self.labels).to(self.device)

    def analyze_image(self, image_path):

        image = self.preprocess(Image.open(image_path)).unsqueeze(0).to(self.device)

        with torch.no_grad():
            image_features = self.model.encode_image(image)
            text_features = self.model.encode_text(self.text_tokens)

            similarity = (image_features @ text_features.T).softmax(dim=-1)

        index = similarity.argmax().item()
        detected_type = self.labels[index]

        return {
            "detected_type": detected_type,
            "suggested_destination": self.destination_map.get(detected_type)
        }