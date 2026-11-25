import concurrent.futures
import hashlib
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("fetch_public", Path(__file__).parents[1]/"scripts/fetch_public_data.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def test_same_destination_concurrent_download_is_atomic(tmp_path):
    source = tmp_path / "original.bin"
    payload = bytes(range(256)) * 16384
    source.write_bytes(payload)
    destination = tmp_path / "downloads"
    destination.mkdir()
    record = {"file_name": "fixture.tar.gz", "url": source.as_uri(),
              "file_size": len(payload), "sample_id": "test-only"}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        receipts = list(pool.map(lambda _: module.download(record, destination), range(4)))
    expected = hashlib.sha256(payload).hexdigest()
    assert all(receipt["status"] == "downloaded" for receipt in receipts)
    assert {receipt["sha256"] for receipt in receipts} == {expected}
    assert (destination / record["file_name"]).read_bytes() == payload
    assert not list(destination.glob("*.partial"))
