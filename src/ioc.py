import re
from dataclasses import dataclass
from typing import List, Dict


@dataclass(frozen=True)
class Finding:
    ioc_type: str
    value: str


def normalize_defang(text: str) -> str:
    '''Нормализует defang:
    - hxxp/hxxps -> http/https
    - [.] -> .
    '''
    text = text.replace("hxxps://", "https://")
    text = text.replace("hxxp://", "http://")
    text = text.replace("[.]", ".")
    return text


def strip_trailing_punct(s: str) -> str:
    return s.rstrip(").,;:]>")


_IPV4_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_URL_RE = re.compile(r"\bhttps?://[^\s'\"<>]+")
_DOMAIN_RE = re.compile(r"\b(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}\b")

_MD5_RE = re.compile(r"\b[a-fA-F0-9]{32}\b")
_SHA1_RE = re.compile(r"\b[a-fA-F0-9]{40}\b")
_SHA256_RE = re.compile(r"\b[a-fA-F0-9]{64}\b")


def extract_ipv4(text: str) -> List[str]:
    return _IPV4_RE.findall(normalize_defang(text))


def extract_emails(text: str) -> List[str]:
    return _EMAIL_RE.findall(normalize_defang(text))


def extract_urls(text: str) -> List[str]:
    text = normalize_defang(text)
    return [strip_trailing_punct(u) for u in _URL_RE.findall(text)]


def extract_domains(text: str) -> List[str]:
    text = normalize_defang(text)
    doms = [strip_trailing_punct(d) for d in _DOMAIN_RE.findall(text)]
    return [d.lower() for d in doms]


def extract_hashes(text: str) -> Dict[str, List[str]]:
    text = normalize_defang(text)
    return {
        "md5": _MD5_RE.findall(text),
        "sha1": _SHA1_RE.findall(text),
        "sha256": _SHA256_RE.findall(text),
    }


def extract_all(text: str) -> List[Finding]:
    findings: List[Finding] = []
    for ip in extract_ipv4(text):
        findings.append(Finding("ipv4", ip))
    for em in extract_emails(text):
        findings.append(Finding("email", em.lower()))
    for url in extract_urls(text):
        findings.append(Finding("url", url.lower()))
    for d in extract_domains(text):
        findings.append(Finding("domain", d.lower()))
    for t, values in extract_hashes(text).items():
        for v in values:
            findings.append(Finding(t, v.lower()))
    return findings
