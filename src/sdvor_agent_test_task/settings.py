from pydantic import computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL


class AgentSettings(BaseSettings):

    model_config = SettingsConfigDict(
        extra='ignore' 
    )

    base_url: str
    model_provider: str
    model_name: str
    api_key: str
    temperature: int
    top_k: int


class DataBaseSettings(BaseSettings):

    model_config = SettingsConfigDict(
        env_prefix="POSTGRES_",
        extra='ignore' 
    )

    test: bool
    user: str
    pw: str
    db: str
    port: str
    host: str
    driver: str

    @computed_field
    @property
    def url(self) -> URL:
        return URL.create(
            drivername=self.driver,
            username=self.user,
            password=self.pw,
            host=self.host,
            port=self.port,
            database=self.db,
        )


class Settings(BaseSettings):

    agent_settings: AgentSettings = AgentSettings(_env_file=".env")
    database_settings: DataBaseSettings = DataBaseSettings(_env_file=".env") 


settings = Settings()
