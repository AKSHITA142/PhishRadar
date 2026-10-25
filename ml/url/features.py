import re
import ipaddress
from urllib.parse import urlsplit
import tldextract

extractor = tldextract.TLDExtract(suffix_list_urls=None)


def extract_url_features(url: str) -> dict:
    """Extract URL-only features without visiting the URL."""

    if not isinstance(url, str) or not url.strip():
        raise ValueError("URL must be a non-empty string.")

    raw_url = url.strip()
    parse_input = raw_url if "://" in raw_url else "//" + raw_url

    try:
        parsed = urlsplit(parse_input)
        hostname = (parsed.hostname or "").lower().rstrip(".")
        netloc = parsed.netloc
    except ValueError:
        parsed = urlsplit("")
        hostname = ""
        netloc = ""

    is_ip = 0
    if hostname:
        try:
            ipaddress.ip_address(hostname)
            is_ip = 1
        except ValueError:
            pass

    if hostname and not is_ip:
        domain_parts = extractor(hostname)
        tld = domain_parts.suffix
        subdomain = domain_parts.subdomain
        registrable_domain = domain_parts.top_domain_under_public_suffix
        subdomain_count = (
            len([part for part in subdomain.split(".") if part])
            if subdomain else 0
        )
    else:
        tld = ""
        subdomain = ""
        registrable_domain = ""
        subdomain_count = 0

    url_length = len(raw_url)
    letter_count = sum(ch.isalpha() for ch in raw_url)
    digit_count = sum(ch.isdigit() for ch in raw_url)

    special_chars = set("!#$%&'()*+,-./:;=?@[]_~")
    special_count = sum(ch in special_chars for ch in raw_url)

    percent_encoding_count = len(
        re.findall(r"%[0-9a-fA-F]{2}", raw_url)
    )
    has_at_symbol = int("@" in netloc)
    has_obfuscation = int(
        has_at_symbol or percent_encoding_count > 0
    )

    denominator = max(url_length, 1)

    return {
        "url_length": url_length,
        "domain_length": len(hostname),
        "is_domain_ip": is_ip,
        "tld_length": len(tld),
        "num_subdomains": subdomain_count,
        "is_https": int(parsed.scheme.lower() == "https"),
        "num_letters": letter_count,
        "letter_ratio": letter_count / denominator,
        "num_digits": digit_count,
        "digit_ratio": digit_count / denominator,
        "num_equals": raw_url.count("="),
        "num_question_marks": raw_url.count("?"),
        "num_ampersands": raw_url.count("&"),
        "num_special_chars": special_count,
        "special_char_ratio": special_count / denominator,
        "has_at_symbol": has_at_symbol,
        "percent_encoding_count": percent_encoding_count,
        "has_obfuscation": has_obfuscation,
        "tld": tld,
        "subdomain": subdomain,
        "registrable_domain": registrable_domain,
    }
