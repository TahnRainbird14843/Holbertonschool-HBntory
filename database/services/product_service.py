import os
from urllib.parse import quote
import requests
from database.services.validation_service import ValidationService


PRODUCT_API_URL = os.environ.get(
        "HBN_PRODUCTS_URL",
        "http://localhost:5001"
)
TIMEOUT_SECONDS = 3


class ProductAPIError(Exception):
    """The Product API is slow, down or returned something unexpected."""
    pass


class ProductService:
    """Provides a list of functions that are used to look up products"""

    @staticmethod
    def get_product(product_id):
        """This returns one product from the Product API.
        Raises an error if the product does not exist, or if the API is down.
        """
        ValidationService.validate_product_id(product_id)
        product_id = str(product_id).strip()
        try:
            response = requests.get(
                    PRODUCT_API_URL
                    + "/api/v1/products/"
                    + quote(product_id, safe=""),
                    timeout=TIMEOUT_SECONDS
            )
        except requests.RequestException:
            raise ProductAPIError(
                    "Product service is unavailable at "
                    + PRODUCT_API_URL
                    + ". Is the Product API container running?"
            )
        if response.status_code == 404:
            raise ValueError(
                    "Product does not exist in the product catalog."
            )
        if response.status_code != 200:
            raise ProductAPIError(
                    "Product service is unavailable. Try again later."
            )
        try:
            product = response.json()
            product["sku"]
        except (ValueError, KeyError, TypeError):
            raise ProductAPIError(
                    "Product service returned an invalid response."
            )
        return product

    @staticmethod
    def get_catalog():
        """This returns the ID and name of every product in the Product API.
        The discontinued products are also included.
        Raises an error if the API is down.
        """

        catalog = {}
        offset = 0
        while True:
            try:
                response = requests.get(
                        PRODUCT_API_URL + "/api/v1/products",
                        params={
                            "limit": 100,
                            "offset": offset,
                            "include_discontinued": "true"
                        },
                        timeout=TIMEOUT_SECONDS
                )
                if response.status_code != 200:
                    raise ProductAPIError(
                            "Product service is unavailable."
                    )
                data = response.json()
                results = data["results"]
                total = data["count"]
            except requests.RequestException:
                raise ProductAPIError(
                        "Product service is unavailable."
                )
            except (ValueError, KeyError, TypeError):
                raise ProductAPIError(
                        "Product service returned an invalid response."
                )
            for product in results:
                catalog[product["sku"]] = product["name"]
            offset += len(results)
            if not results or offset >= total:
                break
        return catalog
