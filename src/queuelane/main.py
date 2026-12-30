"""API composition root."""

from queuelane.config import get_settings
from queuelane.infrastructure.api.app import create_app

app = create_app(get_settings())
