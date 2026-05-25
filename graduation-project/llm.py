import json

from openai import OpenAI


API_KEY = "sk-46214dd09dcf406f8e86ebc2dc6f1d4f"
# API_KEY = "sk-66783e197184d19412b9abfd3ac2ca6ec63167e7fbe4314cce31ca4df1057936"
BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
# BASE_URL = "https://api.qnaigc.com/v1"
MODEL = "Moonshot-Kimi-K2-Instruct"


class OpenAIClient:
    def __init__(self):
        self.client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

        with open("prompt.txt", "r", encoding="utf8") as f:
            system_prompt = f.read()

        self.messages = [{"role": "system", "content": system_prompt}]
    
    def chat(self, message: str) -> dict:
        messages = self.messages.copy()
        messages.append({"role": "user", "content": message})
        response = self.client.chat.completions.create(
            model=MODEL,
            messages=messages,
            extra_body={"enable_thinking": False},
            response_format={"type": "json_object"},
            stream=False
        )
        return json.loads(response.choices[0].message.content)

    def stream(self, message: str):
        messages = self.messages.copy()
        messages.append({"role": "user", "content": message})
        for chunk in self.client.chat.completions.create(
            model=MODEL,
            messages=messages,
            extra_body={"enable_thinking": False},
            response_format={"type": "json_object"},
            stream=True
        ):
            if (content := chunk.choices[0].delta.content) is not None:
                yield content


llm_client = OpenAIClient()


if __name__ == "__main__":
    for content in llm_client.stream("你好"):
        print(content, end="")
