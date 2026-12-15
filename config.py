from openrouter import OpenRouter
from dotenv import load_dotenv
from supabase import create_client, Client
import os

# Load environment variables
load_dotenv()

# Open router config
open_router_client = OpenRouter(api_key=os.getenv("OPENROUTER_SDK_KEY")) 

# Supabase config
profile = "EVAL_DB" if os.getenv("STUDCESS_ENV") == "eval" else "VECTOR_DB"
url = os.getenv(f"{profile}_URL")
key = os.getenv(f"{profile}_KEY")

if not url or not key:
    raise RuntimeError(f"{profile}_URL and {profile}_KEY must be set in .env")
supabase_client = create_client(url, key)

# Model selection
EMBEDDING_MODEL = "qwen/qwen3-embedding-8b"
GENERATION_MODEL="gpt-4o-mini"