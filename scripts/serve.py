"""Run the Averon API server."""

from __future__ import annotations

import uvicorn

from averon.service.api import app


def main() -> None:
    uvicorn.run(app, host="0.0.0.0", port=8000)


if __name__ == "__main__":
    main()