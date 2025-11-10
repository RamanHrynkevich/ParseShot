from groq import Groq
from utils import safe_json_loads

class LLMService:
    def __init__(self, api_key=None):
        self.api_key = api_key
        self.client = None

    def _ensure_client(self):
        if not self.client and self.api_key:
            self.client = Groq(api_key=self.api_key)

    def extract_data(self, text: str, source: str, fields: list[str]):
        self._ensure_client()

        if not self.client:
            return {"error": "Groq API ключ не установлен"}

        fields_str = ", ".join(fields) if fields else "company, position, description, salary"
        prompt = f"""
        You are an information extraction assistant.
        The user uploaded text content from a screenshot from {source}.
        Extract the following fields: {fields_str}.
        Return a valid JSON object with exactly these fields. 
        If a value is missing, use an empty string.

        Text content:
        ---
        {text}
        ---
        """

        resp = self.client.chat.completions.create(
            model="moonshotai/kimi-k2-instruct-0905",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
        )

        return safe_json_loads(resp.choices[0].message.content)
