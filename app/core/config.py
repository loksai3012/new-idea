from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="DISPATCHLAB_", env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://dispatchlab:dispatchlab@localhost:5432/dispatchlab"
    api_key: str = "change-me-local-api-key"
    secret_encryption_key: str = ""
    allow_insecure_dev_urls: bool = True
    dev_destination_hosts: str = "simulator,localhost,127.0.0.1"
    worker_count: int = 4
    poll_interval: float = 1.0
    lease_seconds: float = 30.0
    request_timeout: float = 10.0
    payload_limit_bytes: int = 1_048_576

    @property
    def dev_hosts(self) -> set[str]:
        return {
            host.strip().lower() for host in self.dev_destination_hosts.split(",") if host.strip()
        }


@lru_cache
def get_settings() -> Settings:
    return Settings()
