from dataclasses import dataclass

import requests


class ApiError(Exception):
    def __init__(self, message, status_code=None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code

    def __str__(self):
        if self.status_code is not None:
            return f"[HTTP {self.status_code}] {self.message}"
        return self.message


@dataclass
class Order:
    id: int
    customer: str
    product: str
    quantity: int
    status: str


class OrdersApiClient:
    def __init__(self, base_url, api_key, timeout=5.0):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout

    def _request(self, method, path, json=None):
        url = self.base_url + path
        headers = {"X-API-KEY": self.api_key}
        try:
            resp = requests.request(method, url, headers=headers, json=json, timeout=self.timeout)
        except requests.ConnectionError:
            raise ApiError(f"Nie można połączyć się z serwerem ({url}). Czy działa?")
        except requests.Timeout:
            raise ApiError("Przekroczono czas oczekiwania na odpowiedź serwera.")
        except requests.RequestException as exc:
            raise ApiError(f"Błąd żądania: {exc}")

        if not resp.ok:
            raise ApiError(self._extract_error(resp), resp.status_code)
        return resp

    def _extract_error(self, resp):
        try:
            data = resp.json()
        except ValueError:
            return resp.text or "Nieznany błąd serwera"

        detail = data.get("detail")
        if detail is None:
            return str(data)
        if isinstance(detail, list):
            parts = []
            for item in detail:
                loc = " -> ".join(str(x) for x in item.get("loc", []))
                parts.append(f"{loc}: {item.get('msg', '')}")
            return "; ".join(parts)
        return str(detail)

    def list_orders(self):
        resp = self._request("GET", "/orders")
        return [Order(**item) for item in resp.json()]

    def get_order(self, order_id):
        resp = self._request("GET", f"/orders/{order_id}")
        return Order(**resp.json())

    def create_order(self, customer, product, quantity, status="new"):
        payload = {
            "customer": customer,
            "product": product,
            "quantity": quantity,
            "status": status,
        }
        resp = self._request("POST", "/orders", json=payload)
        return Order(**resp.json())
