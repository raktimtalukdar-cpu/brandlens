from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Azure AI Anthropic
    azure_anthropic_endpoint: str = ""
    azure_anthropic_api_key: str = ""
    azure_deployment_name: str = "razor-agent-core-claude-sonnet-4-6"

    # Optional direct Anthropic key (fallback)
    anthropic_api_key: str = ""

    # Google PageSpeed (optional)
    pagespeed_api_key: str = ""

    port: int = 8001
    cors_origins: str = "http://localhost:5176,http://localhost:5174,http://localhost:5173"

    class Config:
        env_file = ".env"

    @property
    def cors_origins_list(self) -> list:
        return [o.strip() for o in self.cors_origins.split(",")]

    @property
    def has_llm(self) -> bool:
        return bool(self.azure_anthropic_api_key or self.anthropic_api_key)


@lru_cache
def get_settings() -> Settings:
    return Settings()
