"""ComplianceGather — Application configuration via environment variables."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Central app configuration, loaded from .env file."""

    # Application
    app_name: str = "ComplianceGather"
    debug: bool = False

    # Supabase
    supabase_url: str = ""
    supabase_key: str = ""

    # GitHub
    github_token: str = ""
    github_default_org: str = ""

    # DeepSeek (compliance analysis)
    deepseek_api_url: str = "https://asmodeus.free.nf"
    deepseek_default_model: str = "DeepSeek-V3"
    deepseek_timeout: int = 30
    deepseek_max_retries: int = 3

    model_config = {"env_file": ".env"}


settings = Settings()
