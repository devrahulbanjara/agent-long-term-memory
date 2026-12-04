from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Setting(BaseSettings):
    GROQ_API_KEY: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",  # Ignore extra variables in the .env file that are not defined in the class
    )


@lru_cache
def get_settings() -> Setting:
    # Read on first use rather than at import, so importing the app (e.g. in
    # tests) does not require GROQ_API_KEY.
    return Setting()
