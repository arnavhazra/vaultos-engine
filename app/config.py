"""Pydantic Settings + LiteLLM fallback config. Spec §8 tier-3 ladder. Linear: VLT-30, VLT-34."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "dev"

    database_url: str = "postgresql+asyncpg://vaultos_app:vaultos_app@127.0.0.1:5432/vaultos_prod"
    redis_url: str = "redis://127.0.0.1:6379/0"

    # VLM / LLM providers (tier 1 -> tier 2 -> tier 3 failover, spec §8.2)
    gemini_api_key: str = ""
    groq_api_key: str = ""
    openrouter_api_key: str = ""

    # Embeddings (halfvec(1024))
    voyage_api_key: str = ""
    openai_api_key: str = ""

    # Voice STT
    sarvam_api_key: str = ""

    # Meta WhatsApp Cloud API (VLT-47)
    whatsapp_verify_token: str = ""
    whatsapp_access_token: str = ""
    whatsapp_phone_number_id: str = ""

    # Cloudflare R2
    r2_account_id: str = ""
    r2_access_key_id: str = ""
    r2_secret_access_key: str = ""
    r2_bucket: str = "vaultos-prod"


settings = Settings()
