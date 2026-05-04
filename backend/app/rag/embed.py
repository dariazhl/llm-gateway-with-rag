from openai import AzureOpenAI
import os

client = AzureOpenAI(
    api_key=os.getenv("AOAI_KEY"),
    api_version="2024-12-01-preview",
    azure_endpoint=os.getenv("AOAI_ENDPOINT"),
)

def embed(text, config):
    model = config["models"]["embedding"]

    resp = client.embeddings.create(
        model=model,
        input=text
    )
    return resp.data[0].embedding