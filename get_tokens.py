import os
import base64
import requests
import webbrowser
from loguru import logger
import json
from dotenv import load_dotenv
import urllib.parse

def load_vars():
    load_dotenv()
    client_id = os.environ.get("client_id")
    client_secret = os.environ.get("secret")
    redirect_uri = os.environ.get("callback")
    return client_id, client_secret, redirect_uri

def construct_init_auth_url() -> tuple[str, str, str]:
    
    client_id, client_secret, redirect_uri = load_vars()

# debiug
    print("client_id:", client_id)
    print("redirect_uri:", redirect_uri)
#debug

    auth_url = f"https://api.schwabapi.com/v1/oauth/authorize?client_id={client_id}&redirect_uri={urllib.parse.quote(redirect_uri)}"

    logger.info("Click to authenticate:")
    logger.info(auth_url)

    return client_id, client_secret, auth_url


def construct_headers_and_payload(returned_url):
    client_id, client_secret, redirect_uri = load_vars()
    response_code = f"{returned_url[returned_url.index('code=') + 5: returned_url.index('%40')]}@"

    credentials = f"{client_id}:{client_secret}"
    base64_credentials = base64.b64encode(credentials.encode("utf-8")).decode(
        "utf-8"
    )

    headers = {
        "Authorization": f"Basic {base64_credentials}",
        "Content-Type": "application/x-www-form-urlencoded",
    }

    payload = {
        "grant_type": "authorization_code",
        "code": response_code,
        "redirect_uri": redirect_uri,
    }

    return headers, payload


def retrieve_tokens(headers, payload) -> dict:
    init_token_response = requests.post(
        url="https://api.schwabapi.com/v1/oauth/token",
        headers=headers,
        data=payload,
    )

    init_tokens_dict = init_token_response.json()

    return init_tokens_dict

def save_tokens(tokens: dict, path="schwab_tokens.json"):
    with open(path, "w") as f:
        json.dump(tokens, f)

def main():
    client_id, app_secret, cs_auth_url = construct_init_auth_url()
    webbrowser.open(cs_auth_url)

    logger.info("Paste Returned URL:")
    returned_url = input()

    init_token_headers, init_token_payload = construct_headers_and_payload(
        returned_url
    )

    init_tokens_dict = retrieve_tokens(
        headers=init_token_headers, payload=init_token_payload
    )

    save_tokens(init_tokens_dict)

    logger.debug(init_tokens_dict)

    return "Done!"

if __name__ == "__main__":
    main()