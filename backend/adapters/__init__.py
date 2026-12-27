from backend.adapters.base import BaseAdapter
from backend.adapters.bluesky import BlueskyAdapter
from backend.adapters.x_twitter import XTwitterAdapter
from backend.adapters.linkedin import LinkedInAdapter
from backend.adapters.meta import MetaAdapter
from backend.adapters.stub import StubAdapter

ADAPTER_MAP = {
    "bluesky": BlueskyAdapter,
    "x": XTwitterAdapter,
    "linkedin": LinkedInAdapter,
    "facebook": MetaAdapter,
    "instagram": MetaAdapter,
    "tiktok": StubAdapter,
    "youtube": StubAdapter,
    "threads": StubAdapter,
}


def get_adapter(platform: str) -> BaseAdapter:
    cls = ADAPTER_MAP.get(platform, StubAdapter)
    return cls()
