from pydantic_settings import BaseSettings
from typing import List
import os
from pydantic import Field, ConfigDict

class Settings(BaseSettings):
    model_config = ConfigDict(extra='ignore', env_file='.env')

    PROJECT_NAME: str = "video-app"
    API_PREFIX: str = "/api"
    BACKEND_CORS_ORIGINS: List[str] = ["http://56.228.8.24", "http://localhost:5173", "http://localhost:3000"]

    # Database URL - use Postgres for both local and Docker
    DATABASE_URL: str = Field(default="postgresql+asyncpg://postgres:postgres123@72.60.103.246:5432/verifycall", env=False)

    # JWT Settings
    jwt_secret: str = os.getenv("JWT_SECRET", "your-super-secret-jwt-key-change-this")

    # Twilio Settings
    twilio_account_sid: str = os.getenv("TWILIO_ACCOUNT_SID", "your-twilio-account-sid")
    twilio_auth_token: str = os.getenv("TWILIO_AUTH_TOKEN", "your-twilio-auth-token")
    twilio_phone_number: str = os.getenv("TWILIO_PHONE_NUMBER", "+1234567890")

    # Server Settings
    port: str = os.getenv("PORT", "5000")

    SMTP_HOST: str | None = os.getenv("SMTP_HOST")
    SMTP_PORT: int | None = int(os.getenv("SMTP_PORT")) if os.getenv("SMTP_PORT") else None
    SMTP_USER: str | None = os.getenv("SMTP_USER")
    SMTP_PASSWORD: str | None = os.getenv("SMTP_PASSWORD")
    EMAIL_FROM: str | None = os.getenv("EMAIL_FROM")
    EMAIL_TO: str | None = os.getenv("EMAIL_TO")

    AWS_ACCESS_KEY_ID: str | None = os.getenv("AWS_ACCESS_KEY_ID")
    AWS_SECRET_ACCESS_KEY: str | None = os.getenv("AWS_SECRET_ACCESS_KEY")
    AWS_REGION: str | None = os.getenv("AWS_REGION")
    S3_BUCKET: str | None = os.getenv("S3_BUCKET")
    S3_PREFIX: str = os.getenv("S3_PREFIX") or ""

    JITSI_APP_ID: str | None = os.getenv("JITSI_APP_ID")
    JITSI_APP_SECRET: str | None = os.getenv("JITSI_APP_SECRET")
    JITSI_RSA_PRIVATE_KEY: str | None = os.getenv("JITSI_RSA_PRIVATE_KEY")
    JITSI_DOMAIN: str = os.getenv("JITSI_DOMAIN", "meet.jit.si")
666
settings = Settings()
