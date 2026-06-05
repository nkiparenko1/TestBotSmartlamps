"""Catalog loading and product lookup."""
import json
import re
from pathlib import Path
from typing import Any

from backend.config import CATALOG_PATH


def _detect_series(name: str) -> str:
    """Extract product series from product name."""
    upper = name.upper()
    if "FIRE PRO" in upper or "FIRE PRO" in upper.replace("-", " "):
        return "PRO"
    if "FIRE REF" in upper or "FIRE REF" in upper.replace("-", " "):
        return "REF"
    if "FIRE ECO" in upper or "FIRE ECO" in upper.replace("-", " "):
        return "ECO"
    return "UNKNOWN"


def _compact_product(product: dict[str, Any]) -> dict[str, Any]:
    """Normalize product fields for API and prompt."""
    attrs = product.get("attributes", {})
    images = product.get("images", [])
    qty = int(product.get("quantity_total") or 0)
    return {
        "id": product["id"],
        "sku": product["sku"],
        "name": product["name"],
        "series": _detect_series(product["name"]),
        "brand": product.get("brand", "Smart Lamps"),
        "price_rub": product.get("price_rub"),
        "quantity_total": qty,
        "in_stock": qty > 0,
        "images": images,
        "image_urls": [f"/images/{path}" for path in images],
        "power_w": attrs.get("Мощность (Вт)", ""),
        "lumens": attrs.get("Световой поток     (lm)", ""),
        "angle": attrs.get("Угол   (гр)", ""),
        "color": attrs.get("Цвет", ""),
        "ip": attrs.get("IP", ""),
        "warranty_months": attrs.get("Гарантия (мес)", ""),
        "attributes": attrs,
    }


class CatalogService:
    """Loads and serves product catalog from JSON."""

    def __init__(self, catalog_path: Path = CATALOG_PATH) -> None:
        self._path = catalog_path
        self._products: list[dict[str, Any]] = []
        self._by_sku: dict[str, dict[str, Any]] = {}
        self.reload()

    def reload(self) -> None:
        """Load or reload catalog from disk."""
        if not self._path.exists():
            raise FileNotFoundError(f"Catalog not found: {self._path}")

        with open(self._path, encoding="utf-8") as f:
            data = json.load(f)

        self._products = [_compact_product(p) for p in data.get("products", [])]
        self._by_sku = {p["sku"]: p for p in self._products}

    def get_all(self) -> list[dict[str, Any]]:
        """Return all products."""
        return list(self._products)

    def get_by_sku(self, sku: str) -> dict[str, Any] | None:
        """Return product by SKU."""
        return self._by_sku.get(sku)

    def format_for_prompt(self) -> str:
        """Compact catalog text for LLM system prompt."""
        lines = []
        for p in self._products:
            stock = "в наличии" if p["in_stock"] else "нет в наличии"
            lines.append(
                f"- SKU: {p['sku']} | {p['series']} | {p['name']}\n"
                f"  Цена: {p['price_rub']} ₽ | Остаток: {p['quantity_total']} шт. ({stock})\n"
                f"  Мощность: {p['power_w']} Вт | Поток: {p['lumens']} лм | "
                f"Угол: {p['angle']} | IP{p['ip']} | Гарантия: {p['warranty_months']} мес."
            )
        return "\n".join(lines)

    def find_mentioned_products(self, text: str) -> list[dict[str, Any]]:
        """Find products referenced in assistant reply by SKU or short name."""
        found: list[dict[str, Any]] = []
        seen: set[str] = set()

        for product in self._products:
            sku = product["sku"]
            if sku in text and sku not in seen:
                found.append(product)
                seen.add(sku)
                continue

            # Match series + power, e.g. "ECO 100W"
            series = product["series"]
            power = str(product.get("power_w", "")).strip()
            if power and re.search(rf"\b{series}\b.*\b{power}\s*В?т", text, re.I):
                if sku not in seen:
                    found.append(product)
                    seen.add(sku)

        return found[:3]
