from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    kakao_rest_api_key: str
    kakao_redirect_uri: str = "http://localhost:8000/oauth/kakao/callback"
    kakao_client_secret: str | None = None


settings = Settings()
