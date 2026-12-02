from openrouter import OpenRouter
from dotenv import load_dotenv
from supabase import create_client, Client
import os

# Load environment variables
load_dotenv()

# Open router config
open_router_client = OpenRouter(api_key=os.getenv("OPENROUTER_SDK_KEY")) 
print(open_router_client)

# Supabase config
supabase_client = create_client(
    os.getenv("VECTOR_DB_URL"), # type: ignore
    os.getenv("VECTOR_DB_KEY") # type: ignore
)

# Model selection
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "qwen/qwen3-embedding-8b")
GENERATION_MODEL = os.getenv("GENERATION_MODEL", "openai/gpt-4o-mini")