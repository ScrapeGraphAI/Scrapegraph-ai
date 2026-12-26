"""
Scrape_do module
"""

import os
import urllib.parse

import requests
import urllib3


def scrape_do_fetch(
    token, target_url, use_proxy=False, geoCode=None, super_proxy=False
):
    """
    Fetches the IP address of the machine associated with the given URL using Scrape.do.

    API mode sends the token over HTTPS. ``API_SCRAPE_DO_URL`` may include an explicit
    scheme (e.g. ``http://localhost:8000``) for custom endpoints.

    Proxy mode re-signs TLS traffic with the Scrape.do CA, so certificates only verify
    if that CA is trusted. Set ``SCRAPE_DO_CA_BUNDLE`` to the path of a CA bundle that
    includes it to keep verification on; otherwise verification is disabled.

    Args:
        token (str): The API token for Scrape.do service.
        target_url (str): A valid web page URL to fetch its associated IP address.
        use_proxy (bool): Whether to use Scrape.do proxy mode. Default is False.
        geoCode (str, optional): Specify the country code for
        geolocation-based proxies. Default is None.
        super_proxy (bool): If True, use Residential & Mobile Proxy Networks. Default is False.

    Returns:
        str: The raw response from the target URL.
    """
    encoded_url = urllib.parse.quote(target_url)
    if use_proxy:
        proxy_scrape_do_url = os.getenv("PROXY_SCRAPE_DO_URL", "proxy.scrape.do:8080")
        proxy_mode_url = f"http://{token}:@{proxy_scrape_do_url}"
        proxies = {
            "http": proxy_mode_url,
            "https": proxy_mode_url,
        }
        params = (
            {"geoCode": geoCode, "super": str(super_proxy).lower()} if geoCode else {}
        )
        verify = os.getenv("SCRAPE_DO_CA_BUNDLE") or False
        if not verify:
            urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        response = requests.get(
            target_url, proxies=proxies, verify=verify, params=params
        )
    else:
        api_scrape_do_url = os.getenv("API_SCRAPE_DO_URL", "api.scrape.do")
        if "://" not in api_scrape_do_url:
            api_scrape_do_url = f"https://{api_scrape_do_url}"
        url = f"{api_scrape_do_url}?token={token}&url={encoded_url}"
        response = requests.get(url)

    return response.text
