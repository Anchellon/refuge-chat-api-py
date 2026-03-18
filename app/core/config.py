from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Server
    port: int = 3000

    # Ollama
    # ollama_base_url: str = "http://localhost:11434"
    # WSL: use Windows host IP from /etc/resolv.conf nameserver
    ollama_base_url: str = "http://10.255.255.254:11434"
    ollama_model: str = "llama3.2"
    ollama_embedding_model: str = "nomic-embed-text"

    # Vector store — "chroma" or "pgvector"
    vector_store: str = "pgvector"

    # ChromaDB
    # chroma_url: str = "http://localhost:8000"
    # WSL: use Windows host IP to reach Windows-side services
    chroma_url: str = "http://10.255.255.254:8000"
    chroma_collection: str = "pdf-documents"

    # pgvector / PostgreSQL
    # pgvector_host: str = "localhost"
    # WSL: use Windows host IP to reach Windows-side services
    pgvector_host: str = "10.255.255.254"
    pgvector_port: int = 5432
    pgvector_db: str = "sheltertech"
    pgvector_user: str = "postgres"
    pgvector_password: str = "mypassword"
    pgvector_table: str = "service_snapshots"

    # Anthropic
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-4-6"

    # OpenAI
    openai_api_key: str = ""
    openai_model: str = "gpt-4o"


settings = Settings()
