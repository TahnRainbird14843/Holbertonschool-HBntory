import requests
from fastmcp import FastMCP
from database.database_vars import engine, SessionLocal
from database.models.stock import Stock
from sqlalchemy import create_engine

mcp = FastMCP('local_tools')

prune_keys = ['id', 'name', 'description', 'unit_price', 'tags']


@mcp.tool
def get_product_list(message):
    URL = "http://localhost:5001/api/v1/products"

    r = requests.get(url=URL)
    r = r.json()['results']

    keywords = get_keywords(r, message)

    r = prune_data(r, keywords)
    return r


def prune_data(data, keywords):
    pruned = [{
        prune_keys[i]: prod[prune_keys[i]]
        for i in range(len(prune_keys))}
        for prod in data if set(prod[prune_keys[-1]]) & set(keywords)]

    return pruned


def get_keywords(data, message):
    tags = []
    for entry in data:
        tags += entry[prune_keys[-1]]

    tags = list(set(tags))
    tokens = message.split()
    tokens += [token[:-1] for token in tokens]
    tokens = [i.lower() for i in tokens]

    keywords = list(set.intersection(set(tokens), set(tags)))

    return keywords


def query_local_db(data):
    session = SessionLocal()

    result = session.query(Stock.id, Stock.branch_id, Stock.quantity)

    stock = []
    for r in result:
        stock += {'id': r.id, 'branch_id': r.branch_id, 'quantity': r.quantity}

    session.close()

    return stock


if __name__ == "__main__":
    #mcp.run(transport="http")
    print(query_local_db(None))