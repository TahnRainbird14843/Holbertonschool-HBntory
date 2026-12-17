import requests
from fastmcp import FastMCP
from database.database_vars import SessionLocal
from database.models.stock import Stock

mcp = FastMCP('local_tools')

prune_keys = ['id', 'name', 'description', 'unit_price', 'tags']


@mcp.tool
def get_product_list(message: str):
    """Input: a single string containing all keywords from a user request
    
    Returns: a list of dictionaries containing all the related information
    from the database"""

    print("Agent called get_product_list")
    URL = "http://localhost:5001/api/v1/products"

    try:
        r = requests.get(url=URL)
    except BaseException:
        return "Unable to connect to Product API."
    
    r = r.json()['results']

    keywords = get_keywords(r, message)

    r = prune_data(r, keywords)

    r = check_quantity(r)

    return r


def prune_data(data, keywords):
    """This keeps only the products that match the keywords.
    It also removes the product details that are not needed.
    """
    if keywords == None:
        return None

    if keywords == ['all']:
        pruned = [{
            prune_keys[i]: prod[prune_keys[i]]
            for i in range(len(prune_keys))}
            for prod in data]

    else:
        pruned = [{
            prune_keys[i]: prod[prune_keys[i]]
            for i in range(len(prune_keys))}
            for prod in data if set(prod[prune_keys[-1]]) & set(keywords)]

    return pruned


def get_keywords(data, message):
    """This finds the words in the message that match a product tag.
    Returns 'all' if the user asks for all products.
    """
    tokens = message.split()

    if 'all' in tokens:
        return ['all']
    
    tags = []
    for entry in data:
        tags += entry[prune_keys[-1]]

    tags = list(set(tags))
    tokens += [token[:-1] for token in tokens]
    tokens = [i.lower() for i in tokens]

    keywords = list(set.intersection(set(tokens), set(tags)))

    return keywords


def check_quantity(data):
    """This adds the stock quantity to each product.
    Products with a quantity of 0 are not included.
    It matches using the stock ID, not the product_id.
    """
    db = SessionLocal()

    result = db.query(Stock)

    stock = []
    for r in result:
        stock.append({'id': r.id, 'branch_id': r.branch_id, 'quantity': r.quantity})

    db.close()

    available = []

    for prod in data:
        for avail in stock:
            if prod['id'] == avail['id'] and avail['quantity'] != 0:
                available.append(prod | avail)

    return available


if __name__ == "__main__":
    mcp.run(transport="http", host="127.0.0.1", port=8000)
