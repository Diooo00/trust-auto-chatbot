import os
import re
import sqlite3
import unicodedata
from pathlib import Path
from typing import Optional

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "catalog.db"

STOPWORDS = {
    "apa", "saja", "yang", "di", "dan", "untuk", "dengan",
    "apakah", "ada", "bengkel", "mobil", "tersedia", "jual",
    "menjual", "berapa", "harga", "tolong", "carikan", "cari",
    "dong", "kah", "ke", "dari", "ini", "itu", "the"
}


def normalize_text(value: str) -> str:
    value = unicodedata.normalize("NFKD", value or "")
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    value = value.casefold()
    value = re.sub(r"[^a-z0-9\s]", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def search_catalog(
    query: str,
    limit: int = 5,
    item_group: Optional[str] = None,
    include_price: Optional[bool] = None
) -> list[dict]:
    """
    Search the imported workshop catalog.

    item_group:
      - None: search item and service entries
      - "item": search non-SERVIS entries
      - "service": search rows whose Jenis code is SERVIS

    Prices are hidden by default. Set CATALOG_SHOW_PRICE=true
    only after the owner confirms HargaJual is approved for customers.
    Stock is intentionally not exposed because stock/status semantics
    and freshness have not been confirmed.
    """
    if not isinstance(query, str) or not query.strip():
        return []

    if item_group not in (None, "item", "service"):
        raise ValueError("item_group must be None, 'item', or 'service'.")

    limit = max(1, min(int(limit), 20))
    query_norm = normalize_text(query)
    query_tokens = [
        token for token in query_norm.split()
        if token not in STOPWORDS and len(token) > 1
    ]
    query_tokens = list(dict.fromkeys(query_tokens))
    if not query_tokens:
        query_tokens = query_norm.split()

    if include_price is None:
        include_price = os.getenv("CATALOG_SHOW_PRICE", "false").lower() == "true"

    db_uri = f"{DB_PATH.resolve().as_uri()}?mode=ro"

    with sqlite3.connect(db_uri, uri=True) as conn:
        conn.row_factory = sqlite3.Row

        # SKU and barcode exact lookup first (barcode is not unique).
        params = []
        where = []
        if item_group:
            where.append("item_group = ?")
            params.append(item_group)

        code_where = ["lower(no_item) = lower(?)"]
        code_params = [query.strip()]
        if query.strip():
            code_where.append("lower(coalesce(barcode, '')) = lower(?)")
            code_params.append(query.strip())

        code_sql = "SELECT * FROM catalog_items WHERE (" + " OR ".join(code_where) + ")"
        if where:
            code_sql += " AND " + " AND ".join(where)
        exact_rows = conn.execute(code_sql, code_params + params).fetchall()

        
        candidates = exact_rows

        if not candidates:

            # Semua keyword harus cocok dengan nama barang.
            conditions = []
            sql_params = []

            for token in query_tokens:
                conditions.append("lower(name) LIKE ?")
                sql_params.append(f"%{token}%")

            if conditions:

                sql = (
                    "SELECT * FROM catalog_items WHERE "
                    + " AND ".join(conditions)
                )

                if item_group:
                    sql += " AND item_group = ?"
                    sql_params.append(item_group)

                candidates = conn.execute(
                    sql,
                    sql_params
                ).fetchall()
        

    scored = []
    for record in candidates:
        name_norm = normalize_text(record["name"])
        code_norm = normalize_text(record["no_item"])
        barcode_norm = normalize_text(record["barcode"] or "")

        if query_norm in (code_norm, barcode_norm) and query_norm:
            score = 100
        elif query_norm and query_norm == name_norm:
            score = 90
        elif query_norm and query_norm in name_norm:
            score = 75
        else:
            matched = sum(
                1 for token in query_tokens
                if token in name_norm
            )

            # Menolak hasil jika tidak semua keyword cocok.
            if query_tokens and matched < len(query_tokens):
                continue

            if not query_tokens or matched == 0:
                continue

            coverage = matched / len(query_tokens)

            score = 30 + (coverage * 30) + matched

        item = {
            "no_item": record["no_item"],
            "barcode": record["barcode"],
            "name": record["name"],
            "jenis_code": record["jenis_code"],
            "item_group": record["item_group"],
            "unit": record["unit"],
            "catalog_record": True,
            "availability": "not_checked",
            "match_score": round(score, 2)
        }

        if include_price:
            item["sale_price"] = record["sale_price"]

        scored.append(item)

    # Higher score first; item code makes ordering stable.
    scored.sort(key=lambda item: (-item["match_score"], item["name"].casefold(), item["no_item"]))
    return scored[:limit]
