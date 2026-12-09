"""Search commands."""

from __future__ import annotations

from typing import Annotated

import typer

from bluecore_client import SearchScope, SearchType, title_of, uri_of
from bluecore_client.cli import paging, ui
from bluecore_client.cli.context import client, die
from bluecore_client.errors import BluecoreError

#: How many results to show before stopping, when no limit is given.
DEFAULT_SHOW = 20


def register(app: typer.Typer) -> None:
    """Attach ``bluecore search`` as a top-level command."""

    @app.command("search")
    def search(
        query: Annotated[str, typer.Argument(help="What to search for")] = "",
        type: Annotated[
            SearchType,
            typer.Option("--type", "-t", help="Restrict to hubs, works, or instances"),
        ] = SearchType.ALL,
        scope: Annotated[
            SearchScope,
            typer.Option(
                "--scope", "-s", help="Search all fields, titles, or identifiers"
            ),
        ] = SearchScope.ALL,
        limit: Annotated[
            int, typer.Option("--limit", "-n", help="Maximum results to show")
        ] = DEFAULT_SHOW,
        all: Annotated[
            bool, typer.Option("--all", help="Fetch every page, ignoring --limit")
        ] = False,
    ) -> None:
        """Search Blue Core.

        Quote a phrase to match the words in order:

            bluecore search '"le mal joli"'

        Results stream in as each page arrives, so --all starts printing
        immediately rather than after everything has been fetched.
        """
        size = paging.page_size(limit, all=all, cap=paging.SEARCH_MAX_PAGE)
        records = ui.UriRecords()

        try:
            paging.stream(
                client().search(query, type=type, scope=scope, limit=size),
                all=all,
                limit=limit,
                emit=lambda item: records.add(uri_of(item) or "", title_of(item) or ""),
                noun="result",
                json_key="results",
                spinner=f"Searching for {query!r}" if query else "Listing",
            )
        except BluecoreError as error:
            die(error)
