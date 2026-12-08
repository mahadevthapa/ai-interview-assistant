
from groq import Groq
from qdrant_client import QdrantClient

from app.core.config import settings


# Test Groq
print("\nTesting Groq connection...")

groq_client = Groq(
    api_key=settings.GROQ_API_KEY
)

response = groq_client.chat.completions.create(
    model=settings.GROQ_MODEL,
    messages=[
        {
            "role": "user",
            "content": "Say hello in one sentence."
        }
    ]
)

print("Groq connected successfully!")
print(response.choices[0].message.content)


# Test Qdrant
print("\nTesting Qdrant connection...")

qdrant_client = QdrantClient(
    url=settings.QDRANT_URL,
    api_key=settings.QDRANT_API_KEY
)

collections = qdrant_client.get_collections()

print("Qdrant connected successfully!")
print("Existing collections:")

for collection in collections.collections:
    print(collection.name)


print("\nAll connection tests completed!")
