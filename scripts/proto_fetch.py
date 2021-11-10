import requests
from pathlib import Path, PurePath
from urllib.parse import urljoin

def fetch_proto_files(vendorDir, baseUrl, path, files):
    for fileName in files:
        filePath = PurePath(path, fileName)

        url = urljoin(baseUrl, filePath.as_posix())
        resp = requests.get(url)
        resp.raise_for_status()

        localFilePath = Path(vendorDir, filePath)

        localFilePath.parent.mkdir(parents=True, exist_ok=True)

        localFilePath.write_bytes(resp.content)


def main():
    fetch_proto_files(
        "./pykava2/proto", 
        "https://raw.githubusercontent.com/kava-labs/kava/upgrade-v44/proto/",
        "kava/pricefeed/v1beta1" ,
        ["query.proto", "tx.proto", "genesis.proto", "pricefeed.proto"],
    )
    fetch_proto_files(
        "./pykava2/proto", 
        "https://raw.githubusercontent.com/googleapis/googleapis/master/",
        "google/api" ,
        ["annotations.proto", "http.proto"],
    )
    fetch_proto_files(
        "./pykava2/proto", 
        "https://raw.githubusercontent.com/regen-network/protobuf/cosmos/",
        "gogoproto" ,
        ["gogo.proto"],
    )

if __name__ == "__main__":
    main()