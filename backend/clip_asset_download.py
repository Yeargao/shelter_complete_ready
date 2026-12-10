"""Bounded HTTPS transport for the pinned CLIP build assets.

Callers verify the pinned digest before publishing the staged artifact.
"""
from pathlib import Path
import time
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, build_opener


class HTTPSOnly(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if urlsplit(newurl).scheme != 'https':
            raise ValueError('Model download redirect must use HTTPS')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def download(url, destination, limit):
    if urlsplit(url).scheme != 'https':
        raise ValueError('Model download must use HTTPS')
    deadline = time.monotonic() + 180
    size = 0
    with build_opener(HTTPSOnly()).open(url, timeout=15) as source, Path(destination).open('xb') as output:
        if int(source.headers.get('Content-Length', '0')) > limit:
            raise ValueError('Model download exceeds the asset limit')
        while chunk := source.read1(1024 * 1024):
            if time.monotonic() >= deadline:
                raise TimeoutError('Model download exceeded build deadline')
            size += len(chunk)
            if size > limit:
                raise ValueError('Model download exceeds the asset limit')
            output.write(chunk)
    if not size:
        raise ValueError('Model download returned no bytes')
