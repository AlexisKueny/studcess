from openrouter import OpenRouter
from dotenv import load_dotenv
from supabase import create_client, Client
import os

# Load environment variables
load_dotenv()

# Open router config
open_router_client = OpenRouter(api_key=os.getenv("OPENROUTER_SDK_KEY")) 

# Supabase config
url = os.getenv("VECTOR_DB_URL")
key = os.getenv("VECTOR_DB_KEY")
if not url or not key:
    raise RuntimeError("VECTOR_DB_URL and VECTOR_DB_KEY must be set in .env")
supabase_client = create_client(url, key)

# Model selection
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "qwen/qwen3-embedding-8b")
GENERATION_MODEL = os.getenv("GENERATION_MODEL", "openai/gpt-4o-mini")