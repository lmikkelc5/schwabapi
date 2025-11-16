from dotenv import load_dotenv
import os
from loguru import logger
import base64
import json
import requests

def load_vars():
        load_dotenv()
        client_id = os.environ.get("client_id")
        client_secret = os.environ.get("secret")
        redirect_uri = os.environ.get("callback")
        return client_id, client_secret, redirect_uri

def construct_init_auth_url() -> tuple[str, str, str]:
        
        client_id, client_secret, redirect_uri = load_vars()

        auth_url = f"https://api.schwabapi.com/v1/oauth/authorize?client_id={client_id}&redirect_uri={redirect_uri}"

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
            "redirect_uri": "https://127.0.0.1",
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

def load_tokens(path="schwab_tokens.json") -> dict:
        with open(path, "r") as f:
            return json.load(f)

def refresh_tokens() -> dict:
    client_id, client_secret, redirect_uri = load_vars()

    tokens = load_tokens()
    refresh_token = tokens["refresh_token"]

    creds = f"{client_id}:{client_secret}"
    basic = base64.b64encode(creds.encode()).decode()

    headers = {
        "Authorization": f"Basic {basic}",
        "Content-Type": "application/x-www-form-urlencoded",
    }

    data = {
        "grant_type": "refresh_token",
        "refresh_token": refresh_token,
    }

    resp = requests.post(
        "https://api.schwabapi.com/v1/oauth/token",
        headers=headers,
        data=data,
    )

    print("Status:", resp.status_code)
    print("Body:", resp.text)

    resp.raise_for_status()  # will throw if not 2xx

    new_tokens = resp.json()
    save_tokens(new_tokens)
    print("tokens refreshed and saved")
    return new_tokens

if __name__ == "__main__":
    refresh_tokens()
