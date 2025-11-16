import json
import requests

def load_tokens(path="schwab_tokens.json") -> dict:
        with open(path, "r") as f:
            return json.load(f)

def build_header():   
    tokens = load_tokens()  
    headers = {
        "Authorization": f"Bearer {tokens['access_token']}",
        "Accept": "application/json"
    }
    return headers

def get_quotes(symbols): # symbols = "AAPL,MSFT,TSLA"
    headers = build_header()
    url = f"https://api.schwabapi.com/marketdata/v1/quotes?symbols={symbols}"
    resp = requests.get(url, headers=headers)
    return resp.json()

def get_last_price(symbol):
    symbol = symbol.upper()

    get_quotes(symbol)
    data = get_quotes(symbol)
    last_price = data[symbol]['regular']['regularMarketLastPrice']

    # #print(json.dumps(data, indent=2)) # pretty-print the JSON
    # aapl_data = data['AAPL']
    # #print(json.dumps(aapl_data, indent = 2))
    # reg_data = aapl_data['regular']
    # print(json.dumps(reg_data, indent = 2))
    # last_price = reg_data['regularMarketLastPrice']

    return last_price
        
def get_hist(symbol): # figure out how to access the data inside massive dictionary
    headers = build_header()
    symbol = symbol.upper()
    url = (
    f"https://api.schwabapi.com/marketdata/v1/pricehistory?"
    f"symbol={symbol}&"
    f"periodType=month&"
    f"period=1&"
    f"frequencyType=daily&"
    f"frequency=1"
    )
    resp = requests.get(url, headers=headers)
    print(json.dumps(resp.json(), indent = 2))


def main():
    get_hist('prch')


if __name__ == "__main__":
    main()

