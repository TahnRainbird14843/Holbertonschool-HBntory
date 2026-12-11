import requests
from fastmcp import FastMCP

mcp = FastMCP('local_tools')

"""
@mcp.tool
def get_health():
    URL = "http://localhost:5001/health"

    r = requests.get(url=URL)
    return r.json()
"""

@mcp.tool
def get_product_list():
    URL = "http://localhost:5001/api/v1/products"

    r = requests.get(url=URL)
    print(r.json())
    return r.json()
"""

@mcp.tool
def get_products_by_tag(name: str) -> dict:
    URL = "http://localhost:5001/api/v1/products/search?q=" + name

    r = requests.get(url=URL)
    return r.json()


@mcp.tool
def get_product_by_supplier(supplier):
    URL = "http://localhost:5001/api/v1/products/HB-LAP-1001"

    r = requests.get(url=URL)
    return r.json()


@mcp.tool
def get_categories():
    URL = "http://localhost:5001/api/v1/categories"

    r = requests.get(url=URL)
    return r.json()


@mcp.tool
def get_suppliers():
    URL = "http://localhost:5001/api/v1/suppliers"

    r = requests.get(url=URL)
    return r.json()
"""

if __name__ == "__main__":
    mcp.run(transport="http")