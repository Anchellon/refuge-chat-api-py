from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Server
    port: int = 3000

    # Ollama
    # ollama_base_url: str = "http://localhost:11434"
    # WSL: use default gateway IP (ip route | grep default), not nameserver
    ollama_base_url: str = "http://172.26.64.1:11434"
    ollama_model: str = "llama3.2"
    ollama_embedding_model: str = "nomic-embed-text"

    # pgvector / PostgreSQL
    # pgvector_host: str = "localhost"
    # WSL: use default gateway IP (ip route | grep default)
    pgvector_host: str = "172.26.64.1"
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
