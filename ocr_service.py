import requests
import base64
import io

class OCRService:
    def __init__(self, api_key=None):
        self.api_key = api_key

    def process_image(self, image):
        if not self.api_key:
            return {"error": "API ключ не установлен"}

        buffered = io.BytesIO()
        image.save(buffered, format="PNG")
        image_b64 = base64.b64encode(buffered.getvalue()).decode()

        url = f"https://vision.googleapis.com/v1/images:annotate?key={self.api_key}"
        data = {
            "requests": [{
                "image": {"content": image_b64},
                "features": [{"type": "TEXT_DETECTION"}],
                "imageContext": {"languageHints": ["ru", "en"]}
            }]
        }

        r = requests.post(url, json=data)
        if r.status_code != 200:
            return {"error": r.text}

        resp = r.json()
        text = resp["responses"][0].get("textAnnotations", [{}])[0].get("description", "")
        return {"full_text": text}
