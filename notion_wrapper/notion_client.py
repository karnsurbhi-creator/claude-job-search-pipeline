"""
Notion API Python Wrapper
=========================
A complete Python client for the Notion API that removes the limitations
of the Notion MCP connector (no SQL queries, 25-result semantic search cap,
no bulk operations).

Features:
  - Full CRUD for pages and databases
  - Database querying with filters, sorts, and automatic pagination
  - Bulk create/update with rate limiting (3 req/sec, auto-retry on 429)
  - Page tree traversal (recursive children)
  - Search across workspace
  - Property value helpers (read and write Notion's property format)

Auth: Internal integration token (https://www.notion.so/my-integrations)

Usage:
    from notion_client import NotionClient
    notion = NotionClient("ntn_your_token_here")

    # Query a database with filters
    results = notion.db_query("d0e906ac-...", filter={
        "property": "Status", "select": {"equals": "New"}
    })

    # Bulk create pages
    notion.bulk_create_pages("d0e906ac-...", [
        {"Name": "Page 1", "Score": 8},
        {"Name": "Page 2", "Score": 6},
    ])
"""

import os
import time
import json
import logging
from typing import Any, Optional, Union
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from urllib.parse import urlencode

logger = logging.getLogger(__name__)

NOTION_VERSION = "2022-06-28"
BASE_URL = "https://api.notion.com/v1"

# Rate limiter: Notion allows 3 requests/second for integrations
MIN_REQUEST_INTERVAL = 0.34  # ~3 req/sec


class NotionAPIError(Exception):
    """Raised when the Notion API returns an error."""

    def __init__(self, status: int, code: str, message: str):
        self.status = status
        self.code = code
        super().__init__(f"[{status}] {code}: {message}")


class NotionClient:
    """Python client for the Notion API."""

    def __init__(self, token: Optional[str] = None, max_retries: int = 3):
        """
        Args:
            token: Notion internal integration token. Falls back to
                   NOTION_TOKEN environment variable.
            max_retries: Max retries on 429 (rate limit) or 5xx errors.
        """
        self.token = token or os.environ.get("NOTION_TOKEN", "")
        if not self.token:
            raise ValueError(
                "Notion token required. Pass it directly or set NOTION_TOKEN env var."
            )
        self.max_retries = max_retries
        self._last_request_time = 0.0

    # ------------------------------------------------------------------ #
    #  HTTP layer with rate limiting + retries                            #
    # ------------------------------------------------------------------ #

    def _request(
        self,
        method: str,
        endpoint: str,
        body: Optional[dict] = None,
        params: Optional[dict] = None,
    ) -> dict:
        """Make an authenticated request to the Notion API."""
        url = f"{BASE_URL}{endpoint}"
        if params:
            url += "?" + urlencode(params)

        headers = {
            "Authorization": f"Bearer {self.token}",
            "Notion-Version": NOTION_VERSION,
            "Content-Type": "application/json",
        }

        data = json.dumps(body).encode() if body else None

        for attempt in range(self.max_retries + 1):
            # Rate limiting
            elapsed = time.time() - self._last_request_time
            if elapsed < MIN_REQUEST_INTERVAL:
                time.sleep(MIN_REQUEST_INTERVAL - elapsed)

            self._last_request_time = time.time()

            try:
                req = Request(url, data=data, headers=headers, method=method)
                with urlopen(req) as resp:
                    return json.loads(resp.read().decode())
            except HTTPError as e:
                response_body = e.read().decode()
                try:
                    err = json.loads(response_body)
                except json.JSONDecodeError:
                    err = {"code": "unknown", "message": response_body}

                status = e.code

                # Retry on rate limit (429) or server error (5xx)
                if status in (429, 500, 502, 503, 504) and attempt < self.max_retries:
                    if status == 429:
                        retry_after = float(
                            e.headers.get("Retry-After", 1 + attempt)
                        )
                        logger.warning(
                            f"Rate limited. Retrying in {retry_after}s "
                            f"(attempt {attempt + 1}/{self.max_retries})"
                        )
                        time.sleep(retry_after)
                    else:
                        wait = 2 ** attempt
                        logger.warning(
                            f"Server error {status}. Retrying in {wait}s "
                            f"(attempt {attempt + 1}/{self.max_retries})"
                        )
                        time.sleep(wait)
                    continue

                raise NotionAPIError(
                    status, err.get("code", "unknown"), err.get("message", str(err))
                )

    def _get(self, endpoint: str, **params) -> dict:
        return self._request("GET", endpoint, params=params or None)

    def _post(self, endpoint: str, body: Optional[dict] = None) -> dict:
        return self._request("POST", endpoint, body=body)

    def _patch(self, endpoint: str, body: dict) -> dict:
        return self._request("PATCH", endpoint, body=body)

    def _delete(self, endpoint: str) -> dict:
        return self._request("DELETE", endpoint)

    # ------------------------------------------------------------------ #
    #  Pages                                                               #
    # ------------------------------------------------------------------ #

    def get_page(self, page_id: str) -> dict:
        """Retrieve a page by ID."""
        return self._get(f"/pages/{_clean_id(page_id)}")

    def create_page(
        self,
        parent: dict,
        properties: dict,
        children: Optional[list] = None,
        icon: Optional[dict] = None,
        cover: Optional[dict] = None,
    ) -> dict:
        """
        Create a page.

        Args:
            parent: {"database_id": "..."} or {"page_id": "..."}
            properties: Property values (use build_properties() helper)
            children: Optional list of block objects for page content
            icon: Optional icon (emoji or external URL)
            cover: Optional cover image (external URL)
        """
        body: dict = {"parent": parent, "properties": properties}
        if children:
            body["children"] = children
        if icon:
            body["icon"] = icon
        if cover:
            body["cover"] = cover
        return self._post("/pages", body)

    def update_page(
        self,
        page_id: str,
        properties: Optional[dict] = None,
        archived: Optional[bool] = None,
        icon: Optional[dict] = None,
        cover: Optional[dict] = None,
    ) -> dict:
        """Update a page's properties, icon, cover, or archive status."""
        body: dict = {}
        if properties is not None:
            body["properties"] = properties
        if archived is not None:
            body["archived"] = archived
        if icon is not None:
            body["icon"] = icon
        if cover is not None:
            body["cover"] = cover
        return self._patch(f"/pages/{_clean_id(page_id)}", body)

    def archive_page(self, page_id: str) -> dict:
        """Archive (soft-delete) a page."""
        return self.update_page(page_id, archived=True)

    def restore_page(self, page_id: str) -> dict:
        """Restore an archived page."""
        return self.update_page(page_id, archived=False)

    def get_page_property(self, page_id: str, property_id: str) -> dict:
        """Retrieve a specific property value (handles pagination for large values)."""
        return self._get(
            f"/pages/{_clean_id(page_id)}/properties/{property_id}"
        )

    # ------------------------------------------------------------------ #
    #  Databases                                                           #
    # ------------------------------------------------------------------ #

    def get_database(self, database_id: str) -> dict:
        """Retrieve a database schema (properties, title, etc.)."""
        return self._get(f"/databases/{_clean_id(database_id)}")

    def create_database(
        self,
        parent: dict,
        title: list,
        properties: dict,
        is_inline: bool = False,
    ) -> dict:
        """
        Create a database.

        Args:
            parent: {"page_id": "..."} — databases live inside pages
            title: Rich text array for the database title
            properties: Schema definition (property name → type config)
            is_inline: If True, appears inline in the parent page
        """
        body = {
            "parent": parent,
            "title": title,
            "properties": properties,
            "is_inline": is_inline,
        }
        return self._post("/databases", body)

    def update_database(
        self,
        database_id: str,
        title: Optional[list] = None,
        properties: Optional[dict] = None,
    ) -> dict:
        """Update a database's title or schema."""
        body: dict = {}
        if title is not None:
            body["title"] = title
        if properties is not None:
            body["properties"] = properties
        return self._patch(f"/databases/{_clean_id(database_id)}", body)

    def db_query(
        self,
        database_id: str,
        filter: Optional[dict] = None,
        sorts: Optional[list] = None,
        page_size: int = 100,
        max_pages: Optional[int] = None,
    ) -> list[dict]:
        """
        Query a database with optional filter and sort. Returns ALL matching
        pages by automatically paginating (unless max_pages is set).

        Args:
            database_id: The database to query
            filter: Notion filter object
            sorts: List of sort objects
            page_size: Results per API call (max 100)
            max_pages: Stop after this many API calls (None = get everything)

        Returns:
            List of page objects
        """
        body: dict = {"page_size": min(page_size, 100)}
        if filter:
            body["filter"] = filter
        if sorts:
            body["sorts"] = sorts

        all_results = []
        pages_fetched = 0

        while True:
            resp = self._post(f"/databases/{_clean_id(database_id)}/query", body)
            all_results.extend(resp.get("results", []))
            pages_fetched += 1

            if max_pages and pages_fetched >= max_pages:
                break
            if not resp.get("has_more"):
                break

            body["start_cursor"] = resp["next_cursor"]

        return all_results

    def db_query_all(
        self,
        database_id: str,
        filter: Optional[dict] = None,
        sorts: Optional[list] = None,
    ) -> list[dict]:
        """Query a database and return ALL rows (no page limit). Alias for db_query."""
        return self.db_query(database_id, filter=filter, sorts=sorts)

    # ------------------------------------------------------------------ #
    #  Blocks (page content + traversal)                                   #
    # ------------------------------------------------------------------ #

    def get_block(self, block_id: str) -> dict:
        """Retrieve a single block."""
        return self._get(f"/blocks/{_clean_id(block_id)}")

    def get_block_children(
        self, block_id: str, page_size: int = 100
    ) -> list[dict]:
        """Get all children of a block (auto-paginates)."""
        results = []
        params: dict = {"page_size": min(page_size, 100)}

        while True:
            resp = self._get(f"/blocks/{_clean_id(block_id)}/children", **params)
            results.extend(resp.get("results", []))
            if not resp.get("has_more"):
                break
            params["start_cursor"] = resp["next_cursor"]

        return results

    def append_block_children(self, block_id: str, children: list[dict]) -> dict:
        """Append child blocks to a page or block."""
        return self._patch(
            f"/blocks/{_clean_id(block_id)}/children",
            {"children": children},
        )

    def update_block(self, block_id: str, updates: dict) -> dict:
        """Update a block's content or type-specific fields."""
        return self._patch(f"/blocks/{_clean_id(block_id)}", updates)

    def delete_block(self, block_id: str) -> dict:
        """Delete (archive) a block."""
        return self._delete(f"/blocks/{_clean_id(block_id)}")

    def traverse_page(
        self, page_id: str, max_depth: int = 10, _current_depth: int = 0
    ) -> list[dict]:
        """
        Recursively traverse a page's entire block tree.

        Returns a nested structure where each block dict has an added
        "children_blocks" key containing its child blocks (also traversed).

        Args:
            page_id: The page (or block) ID to start from
            max_depth: Maximum recursion depth
        """
        if _current_depth >= max_depth:
            return []

        children = self.get_block_children(page_id)

        for block in children:
            if block.get("has_children"):
                block["children_blocks"] = self.traverse_page(
                    block["id"], max_depth, _current_depth + 1
                )
            else:
                block["children_blocks"] = []

        return children

    # ------------------------------------------------------------------ #
    #  Search                                                              #
    # ------------------------------------------------------------------ #

    def search(
        self,
        query: str = "",
        filter_type: Optional[str] = None,
        sort_direction: str = "descending",
        sort_timestamp: str = "last_edited_time",
        page_size: int = 100,
        max_pages: Optional[int] = None,
    ) -> list[dict]:
        """
        Search across the workspace. Returns all results (auto-paginates).

        Args:
            query: Search query string (empty = return everything)
            filter_type: "page" or "database" to filter result types
            sort_direction: "ascending" or "descending"
            sort_timestamp: "last_edited_time" (only option currently)
            page_size: Results per API call (max 100)
            max_pages: Stop after N API calls
        """
        body: dict = {
            "page_size": min(page_size, 100),
            "sort": {
                "direction": sort_direction,
                "timestamp": sort_timestamp,
            },
        }
        if query:
            body["query"] = query
        if filter_type:
            body["filter"] = {"value": filter_type, "property": "object"}

        all_results = []
        pages_fetched = 0

        while True:
            resp = self._post("/search", body)
            all_results.extend(resp.get("results", []))
            pages_fetched += 1

            if max_pages and pages_fetched >= max_pages:
                break
            if not resp.get("has_more"):
                break

            body["start_cursor"] = resp["next_cursor"]

        return all_results

    # ------------------------------------------------------------------ #
    #  Bulk operations                                                     #
    # ------------------------------------------------------------------ #

    def bulk_create_pages(
        self,
        database_id: str,
        rows: list[dict],
        batch_size: int = 10,
        on_error: str = "skip",
    ) -> dict:
        """
        Create many pages in a database.

        Args:
            database_id: Target database
            rows: List of property dicts. Each dict maps property names to
                  simple Python values — use build_properties() to convert
                  if you need Notion-format properties, or pass raw Notion
                  property objects.
            batch_size: Log progress every N pages
            on_error: "skip" to continue on error, "raise" to stop

        Returns:
            {"created": [page_objects], "errors": [(index, error)]}
        """
        parent = {"database_id": _clean_id(database_id)}
        created = []
        errors = []

        for i, row in enumerate(rows):
            try:
                page = self.create_page(parent=parent, properties=row)
                created.append(page)
                if (i + 1) % batch_size == 0:
                    logger.info(f"Created {i + 1}/{len(rows)} pages")
            except NotionAPIError as e:
                logger.error(f"Row {i} failed: {e}")
                if on_error == "raise":
                    raise
                errors.append((i, str(e)))

        logger.info(
            f"Bulk create done: {len(created)} created, {len(errors)} errors"
        )
        return {"created": created, "errors": errors}

    def bulk_update_pages(
        self,
        updates: list[tuple[str, dict]],
        batch_size: int = 10,
        on_error: str = "skip",
    ) -> dict:
        """
        Update many pages.

        Args:
            updates: List of (page_id, properties_dict) tuples
            batch_size: Log progress every N pages
            on_error: "skip" or "raise"

        Returns:
            {"updated": [page_objects], "errors": [(index, error)]}
        """
        updated = []
        errors = []

        for i, (page_id, props) in enumerate(updates):
            try:
                page = self.update_page(page_id, properties=props)
                updated.append(page)
                if (i + 1) % batch_size == 0:
                    logger.info(f"Updated {i + 1}/{len(updates)} pages")
            except NotionAPIError as e:
                logger.error(f"Page {page_id} failed: {e}")
                if on_error == "raise":
                    raise
                errors.append((i, str(e)))

        logger.info(
            f"Bulk update done: {len(updated)} updated, {len(errors)} errors"
        )
        return {"updated": updated, "errors": errors}

    def bulk_archive_pages(
        self, page_ids: list[str], on_error: str = "skip"
    ) -> dict:
        """Archive (soft-delete) many pages."""
        updates = [(pid, {}) for pid in page_ids]
        archived = []
        errors = []

        for i, pid in enumerate(page_ids):
            try:
                self.archive_page(pid)
                archived.append(pid)
            except NotionAPIError as e:
                if on_error == "raise":
                    raise
                errors.append((i, str(e)))

        return {"archived": archived, "errors": errors}

    # ------------------------------------------------------------------ #
    #  Users                                                               #
    # ------------------------------------------------------------------ #

    def list_users(self) -> list[dict]:
        """List all users in the workspace."""
        results = []
        params: dict = {}
        while True:
            resp = self._get("/users", **params)
            results.extend(resp.get("results", []))
            if not resp.get("has_more"):
                break
            params["start_cursor"] = resp["next_cursor"]
        return results

    def get_user(self, user_id: str) -> dict:
        """Get a user by ID."""
        return self._get(f"/users/{user_id}")

    def get_me(self) -> dict:
        """Get the bot user (the integration itself)."""
        return self._get("/users/me")

    # ------------------------------------------------------------------ #
    #  Comments                                                            #
    # ------------------------------------------------------------------ #

    def add_comment(self, page_id: str, rich_text: list[dict]) -> dict:
        """Add a comment to a page."""
        return self._post(
            "/comments",
            {"parent": {"page_id": _clean_id(page_id)}, "rich_text": rich_text},
        )

    def get_comments(self, block_id: str) -> list[dict]:
        """Get all comments on a block/page."""
        results = []
        params = {"block_id": _clean_id(block_id)}
        while True:
            resp = self._get("/comments", **params)
            results.extend(resp.get("results", []))
            if not resp.get("has_more"):
                break
            params["start_cursor"] = resp["next_cursor"]
        return results


# ====================================================================== #
#  Property helpers                                                       #
# ====================================================================== #

def build_properties(schema: dict, values: dict) -> dict:
    """
    Convert simple Python values into Notion property format using a
    database schema (from get_database()["properties"]).

    Args:
        schema: The database's "properties" dict from get_database()
        values: Dict mapping property names to simple Python values

    Returns:
        Dict of Notion-formatted property objects

    Example:
        schema = notion.get_database("db_id")["properties"]
        props = build_properties(schema, {
            "Name": "My Page",
            "Score": 8,
            "Done": True,
            "Status": "New",
            "Tags": ["urgent", "review"],
            "URL": "https://example.com",
            "Due Date": "2025-01-15",
        })
        notion.create_page(parent={"database_id": "db_id"}, properties=props)
    """
    result = {}

    for name, value in values.items():
        if name not in schema:
            logger.warning(f"Property '{name}' not in schema, skipping")
            continue

        prop_schema = schema[name]
        prop_type = prop_schema["type"]
        result[name] = _to_notion_value(prop_type, value)

    return result


def read_property(prop: dict) -> Any:
    """
    Extract a simple Python value from a Notion property object.

    Args:
        prop: A single property value from a page's "properties" dict

    Returns:
        The value as a Python native type (str, int, bool, list, etc.)
    """
    prop_type = prop.get("type", "")

    extractors = {
        "title": lambda p: _extract_rich_text(p.get("title", [])),
        "rich_text": lambda p: _extract_rich_text(p.get("rich_text", [])),
        "number": lambda p: p.get("number"),
        "select": lambda p: (p.get("select") or {}).get("name"),
        "multi_select": lambda p: [o["name"] for o in p.get("multi_select", [])],
        "status": lambda p: (p.get("status") or {}).get("name"),
        "date": lambda p: p.get("date"),
        "checkbox": lambda p: p.get("checkbox", False),
        "url": lambda p: p.get("url"),
        "email": lambda p: p.get("email"),
        "phone_number": lambda p: p.get("phone_number"),
        "formula": lambda p: _extract_formula(p.get("formula", {})),
        "rollup": lambda p: _extract_rollup(p.get("rollup", {})),
        "relation": lambda p: [r["id"] for r in p.get("relation", [])],
        "people": lambda p: [u.get("name", u["id"]) for u in p.get("people", [])],
        "files": lambda p: [
            f.get("external", {}).get("url") or f.get("file", {}).get("url")
            for f in p.get("files", [])
        ],
        "created_time": lambda p: p.get("created_time"),
        "created_by": lambda p: (p.get("created_by") or {}).get("name"),
        "last_edited_time": lambda p: p.get("last_edited_time"),
        "last_edited_by": lambda p: (p.get("last_edited_by") or {}).get("name"),
        "unique_id": lambda p: (
            f"{(p.get('unique_id') or {}).get('prefix', '')}-"
            f"{(p.get('unique_id') or {}).get('number', '')}"
        ),
    }

    extractor = extractors.get(prop_type)
    if extractor:
        return extractor(prop)

    return prop.get(prop_type)


def read_all_properties(page: dict) -> dict:
    """
    Extract all properties from a page as simple Python values.

    Args:
        page: A page object from the API

    Returns:
        Dict mapping property names to Python values
    """
    result = {}
    for name, prop in page.get("properties", {}).items():
        result[name] = read_property(prop)
    return result


# ====================================================================== #
#  Filter builder helpers                                                  #
# ====================================================================== #

class F:
    """
    Convenience filter builder.

    Usage:
        # Simple filter
        f = F.select("Status", "equals", "New")

        # Compound filter
        f = F.and_(
            F.select("Status", "equals", "New"),
            F.number("Fit Score", "greater_than_or_equal_to", 6),
        )

        # Use in query
        results = notion.db_query("db_id", filter=f)
    """

    @staticmethod
    def _prop(prop_name: str, prop_type: str, condition: str, value: Any) -> dict:
        return {"property": prop_name, prop_type: {condition: value}}

    @staticmethod
    def checkbox(prop: str, condition: str, value: bool) -> dict:
        return F._prop(prop, "checkbox", condition, value)

    @staticmethod
    def date(prop: str, condition: str, value: Union[str, dict]) -> dict:
        return F._prop(prop, "date", condition, value)

    @staticmethod
    def number(prop: str, condition: str, value: Union[int, float]) -> dict:
        return F._prop(prop, "number", condition, value)

    @staticmethod
    def rich_text(prop: str, condition: str, value: str) -> dict:
        return F._prop(prop, "rich_text", condition, value)

    @staticmethod
    def select(prop: str, condition: str, value: str) -> dict:
        return F._prop(prop, "select", condition, value)

    @staticmethod
    def multi_select(prop: str, condition: str, value: str) -> dict:
        return F._prop(prop, "multi_select", condition, value)

    @staticmethod
    def status(prop: str, condition: str, value: str) -> dict:
        return F._prop(prop, "status", condition, value)

    @staticmethod
    def title(prop: str, condition: str, value: str) -> dict:
        return F._prop(prop, "title", condition, value)

    @staticmethod
    def url(prop: str, condition: str, value: str) -> dict:
        return F._prop(prop, "url", condition, value)

    @staticmethod
    def relation(prop: str, condition: str, value: str = "") -> dict:
        if condition in ("is_empty", "is_not_empty"):
            return {"property": prop, "relation": {condition: True}}
        return F._prop(prop, "relation", condition, value)

    @staticmethod
    def formula(prop: str, formula_type: str, condition: str, value: Any) -> dict:
        return {"property": prop, "formula": {formula_type: {condition: value}}}

    @staticmethod
    def and_(*filters: dict) -> dict:
        return {"and": list(filters)}

    @staticmethod
    def or_(*filters: dict) -> dict:
        return {"or": list(filters)}


# ====================================================================== #
#  Sort builder                                                            #
# ====================================================================== #

class S:
    """
    Convenience sort builder.

    Usage:
        sorts = [S.desc("Fit Score"), S.asc("Date Found")]
        results = notion.db_query("db_id", sorts=sorts)
    """

    @staticmethod
    def asc(property_name: str) -> dict:
        return {"property": property_name, "direction": "ascending"}

    @staticmethod
    def desc(property_name: str) -> dict:
        return {"property": property_name, "direction": "descending"}

    @staticmethod
    def created_asc() -> dict:
        return {"timestamp": "created_time", "direction": "ascending"}

    @staticmethod
    def created_desc() -> dict:
        return {"timestamp": "created_time", "direction": "descending"}

    @staticmethod
    def edited_asc() -> dict:
        return {"timestamp": "last_edited_time", "direction": "ascending"}

    @staticmethod
    def edited_desc() -> dict:
        return {"timestamp": "last_edited_time", "direction": "descending"}


# ====================================================================== #
#  Internal helpers                                                        #
# ====================================================================== #

def _clean_id(id_str: str) -> str:
    """Remove dashes from a Notion ID if present."""
    return id_str.replace("-", "") if len(id_str) == 36 else id_str


def _extract_rich_text(rich_text: list) -> str:
    """Extract plain text from a rich_text array."""
    return "".join(t.get("plain_text", "") for t in rich_text)


def _extract_formula(formula: dict) -> Any:
    """Extract value from a formula property."""
    f_type = formula.get("type", "")
    return formula.get(f_type)


def _extract_rollup(rollup: dict) -> Any:
    """Extract value from a rollup property."""
    r_type = rollup.get("type", "")
    if r_type == "array":
        return [read_property(item) for item in rollup.get("array", [])]
    return rollup.get(r_type)


def _to_notion_value(prop_type: str, value: Any) -> dict:
    """Convert a Python value to a Notion property value object."""
    if value is None:
        # Clear the property
        converters_none = {
            "title": {"title": []},
            "rich_text": {"rich_text": []},
            "number": {"number": None},
            "select": {"select": None},
            "multi_select": {"multi_select": []},
            "date": {"date": None},
            "checkbox": {"checkbox": False},
            "url": {"url": None},
            "email": {"email": None},
            "phone_number": {"phone_number": None},
            "relation": {"relation": []},
            "files": {"files": []},
            "people": {"people": []},
        }
        return converters_none.get(prop_type, {prop_type: None})

    converters = {
        "title": lambda v: {"title": [{"text": {"content": str(v)}}]},
        "rich_text": lambda v: {"rich_text": [{"text": {"content": str(v)}}]},
        "number": lambda v: {"number": v if isinstance(v, (int, float)) else float(v)},
        "select": lambda v: {"select": {"name": str(v)}},
        "multi_select": lambda v: {
            "multi_select": [
                {"name": str(item)} for item in (v if isinstance(v, list) else [v])
            ]
        },
        "status": lambda v: {"status": {"name": str(v)}},
        "date": lambda v: {
            "date": v
            if isinstance(v, dict)
            else {"start": str(v)}
        },
        "checkbox": lambda v: {"checkbox": bool(v)},
        "url": lambda v: {"url": str(v) if v else None},
        "email": lambda v: {"email": str(v)},
        "phone_number": lambda v: {"phone_number": str(v)},
        "relation": lambda v: {
            "relation": [
                {"id": _clean_id(r)} for r in (v if isinstance(v, list) else [v])
            ]
        },
        "files": lambda v: {
            "files": [
                {"name": url.split("/")[-1], "external": {"url": url}}
                for url in (v if isinstance(v, list) else [v])
            ]
        },
        "people": lambda v: {
            "people": [
                {"id": uid} for uid in (v if isinstance(v, list) else [v])
            ]
        },
    }

    converter = converters.get(prop_type)
    if converter:
        return converter(value)

    # Fallback: return as-is (for types we don't handle)
    return {prop_type: value}
