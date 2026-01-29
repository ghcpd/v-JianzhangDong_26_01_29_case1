"""Fake UserAgent library for getting random browser user agents.

Now supports metadata-rich schemas with filtering (os, version, channel, usage_pct)
while remaining backward compatible with legacy list-of-strings data.
"""

from .fake import FakeUserAgent

__version__ = "1.2.0"
__all__ = ["FakeUserAgent"]
