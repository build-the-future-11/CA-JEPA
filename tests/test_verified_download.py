import importlib.util
import http.client
from pathlib import Path

import pytest


SCRIPT = Path(__file__).parents[1] / "scripts" / "download_verified_range.py"
SPEC = importlib.util.spec_from_file_location("download_verified_range", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def test_content_range_parser():
    assert MODULE.parse_content_range("bytes 0-7/19") == (0, 7, 19)
    with pytest.raises(ValueError, match="Invalid Content-Range"):
        MODULE.parse_content_range("0-7/19")


def test_digest(tmp_path: Path):
    target = tmp_path / "payload"
    target.write_bytes(b"abc")
    assert MODULE.digest(target, "md5") == "900150983cd24fb0d6963f7d28e17f72"


def test_partial_transport_read_resumes_at_verified_remainder(monkeypatch):
    class Response:
        @property
        def headers(self):return {'Content-Range':'bytes 2-4/9' if len(requests)==1 else 'bytes 3-4/9'}
        def __enter__(self):return self
        def __exit__(self, *args):pass
        def read(self):
            if len(requests)==1:raise http.client.IncompleteRead(b'c',2)
            return b'de'
    requests=[]
    def open_request(request, timeout):
        requests.append(request.get_header('Range'))
        return Response()
    monkeypatch.setattr(MODULE.urllib.request,'urlopen',open_request)
    monkeypatch.setattr(MODULE.time,'sleep',lambda _:None)
    assert MODULE.fetch_range('https://example.org/file',2,4,9,2,1)==b'cde'
    assert requests==['bytes=2-4','bytes=3-4']


def test_server_ignoring_range_cannot_append_wrong_bytes(monkeypatch):
    class Response:
        headers = {'Content-Range':'bytes 0-8/9'}
        def __enter__(self):return self
        def __exit__(self,*args):pass
        def read(self):raise AssertionError('Wrong range must be rejected before read')
    monkeypatch.setattr(MODULE.urllib.request,'urlopen',lambda *a,**k:Response())
    with pytest.raises(RuntimeError,match='failed after'):
        MODULE.fetch_range('https://example.org/file',2,4,9,1,1)
