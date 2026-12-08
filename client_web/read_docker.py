import requests
import asyncio


def get_health():
    URL = "http://localhost:5000/health"

    r = requests.get(url=URL)
    return r.json()


def get_product_list():
    URL = "http://localhost:5000/api/v1/products"

    r = requests.get(url=URL)
    return r.json()


def get_products_by_tag(name):
    URL = "http://localhost:5000/api/v1/products/search?q=" + name

    r = requests.get(url=URL)
    return r.json()


def get_product_by_supplier(supplier):
    URL = "http://localhost:5000/api/v1/products/HB-LAP-1001"

    r = requests.get(url=URL)
    return r.json()


def get_categories():
    URL = "http://localhost:5000/api/v1/categories"

    r = requests.get(url=URL)
    return r.json()


def get_suppliers():
    URL = "http://localhost:5001/api/v1/suppliers"

    r = requests.get(url=URL)
    return r.json()


if __name__ == "__main__":
    print(get_suppliers())