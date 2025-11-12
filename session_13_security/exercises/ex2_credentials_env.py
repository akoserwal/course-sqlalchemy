"""
Exercise 2: Secure Credential Management

Goals:
- Load DB credentials from environment variables
- Avoid hardcoding secrets
- Validate required settings
"""

import os
from dataclasses import dataclass


@dataclass
class Settings:
    database_url: str

    @classmethod
    def from_env(cls) -> "Settings":
        url = os.getenv("DATABASE_URL")
        if not url:
            raise RuntimeError("DATABASE_URL not set")
        return cls(database_url=url)


def main():
    try:
        s = Settings.from_env()
        print("Loaded settings OK (redacted):", s.database_url.split("@")[-1])
    except RuntimeError as e:
        print("Missing configuration:", e)
        print("Set with: export DATABASE_URL='postgresql://user:pass@host/db'")


if __name__ == "__main__":
    main()
