import requests
import os


def download_proto(repo_owner, repo_name, git_ref, path, target_path):
    """
    Downloads proto files from a GitHub repository.

    Args:
        repo_owner (str): The owner of the GitHub repository.
        repo_name (str): The name of the GitHub repository.
        git_ref (str): The git reference (branch, commit, or tag name).
        path (str): The path to the folder or file containing the proto files.
                     If it's a folder, all subdirectories and their files will be downloaded.
                     If it's a file, only that file will be downloaded.
        target_path (str): The local target directory to save the downloaded files.

    Raises:
        requests.HTTPError: If there is an error in the HTTP request.

    Returns:
        None
    """
    base_url = "https://api.github.com"
    endpoint = f"/repos/{repo_owner}/{repo_name}/contents/{path}?ref={git_ref}"
    headers = {"Accept": "application/vnd.github.v3+json"}
    response = requests.get(base_url + endpoint, headers=headers)
    response.raise_for_status()

    contents = response.json()
    if isinstance(contents, dict):
        contents = [
            contents
        ]  # Convert single file response to list for uniform handling

    for item in contents:
        if item.get("type") == "file" and item.get("name", "").endswith(".proto"):
            file_url = item["download_url"]
            file_path = os.path.join(target_path, item["name"])

            response = requests.get(file_url)
            response.raise_for_status()

            os.makedirs(target_path, exist_ok=True)
            with open(file_path, "wb") as file:
                file.write(response.content)

        elif item.get("type") == "dir":
            subdir_path = os.path.join(path, item["name"])
            subdir_target_path = os.path.join(target_path, item["name"])
            os.makedirs(subdir_target_path, exist_ok=True)
            download_proto(
                repo_owner, repo_name, git_ref, subdir_path, subdir_target_path
            )


def main():
    kava_ref = "v0.25.1"

    # Third Party Protos

    # download_proto(
    #     "Kava-Labs",
    #     "kava",
    #     kava_ref,
    #     "third_party/proto/google/protobuf",
    #     "proto/google/protobuf",
    # )
    # download_proto(
    #     "Kava-Labs", "kava", kava_ref, "third_party/proto/gogoproto", "proto/gogoproto"
    # )
    # download_proto(
    #     "Kava-Labs", "kava", kava_ref, "third_party/proto/cosmos_proto", "proto/cosmos_proto"
    # )

    # python proto compiler complained without these
    # download_proto(
    #     "protocolbuffers",
    #     "protobuf",
    #     "v21.9",
    #     "src/google/protobuf/descriptor.proto",
    #     "proto/google/protobuf",
    # )
    # download_proto(
    #     "protocolbuffers",
    #     "protobuf",
    #     "v21.9",
    #     "src/google/protobuf/duration.proto",
    #     "proto/google/protobuf",
    # )
    # download_proto(
    #     "protocolbuffers",
    #     "protobuf",
    #     "v21.9",
    #     "src/google/protobuf/timestamp.proto",
    #     "proto/google/protobuf",
    # )

    # Cosmos Protos

    # download_proto(
    #     "Kava-Labs",
    #     "kava",
    #     kava_ref,
    #     "third_party/proto/cosmos/base/kv",
    #     "proto/cosmos/base/kv",
    # )
    # download_proto(
    #     "Kava-Labs",
    #     "kava",
    #     kava_ref,
    #     "third_party/proto/cosmos/base/query",
    #     "proto/cosmos/base/query",
    # )
    # download_proto(
    #     "Kava-Labs",
    #     "kava",
    #     kava_ref,
    #     "third_party/proto/cosmos/base/v1beta1",
    #     "proto/cosmos/base/v1beta1",
    # )
    # download_proto(
    #     "Kava-Labs",
    #     "kava",
    #     kava_ref,
    #     "third_party/proto/cosmos/bank",
    #     "proto/cosmos/bank",
    # )
    # download_proto(
    #     "Kava-Labs",
    #     "kava",
    #     kava_ref,
    #     "third_party/proto/cosmos/msg",
    #     "proto/cosmos/msg",
    # )
    # download_proto(
    #     "Kava-Labs",
    #     "kava",
    #     kava_ref,
    #     "third_party/proto/cosmos/tx",
    #     "proto/cosmos/tx",
    # )
    # download_proto(
    #     "Kava-Labs",
    #     "kava",
    #     kava_ref,
    #     "third_party/proto/cosmos/crypto/multisig",
    #     "proto/cosmos/crypto/multisig",
    # )
    # download_proto(
    #     "Kava-Labs",
    #     "kava",
    #     kava_ref,
    #     "third_party/proto/cosmos/base/abci",
    #     "proto/cosmos/base/abci",
    # )
    # download_proto(
    #     "Kava-Labs",
    #     "kava",
    #     kava_ref,
    #     "third_party/proto/tendermint/types",
    #     "proto/tendermint/types",
    # )
    # download_proto(
    #     "Kava-Labs",
    #     "kava",
    #     kava_ref,
    #     "third_party/proto/tendermint/crypto",
    #     "proto/tendermint/crypto",
    # )
    # download_proto(
    #     "Kava-Labs",
    #     "kava",
    #     kava_ref,
    #     "third_party/proto/tendermint/version",
    #     "proto/tendermint/version",
    # )
    download_proto(
        "Kava-Labs",
        "kava",
        kava_ref,
        "third_party/proto/tendermint/abci",
        "proto/tendermint/abci",
    )

    # Kava Protos

    # download_proto(
    #     "Kava-Labs",
    #     "kava",
    #     kava_ref,
    #     "proto/kava/bep3",
    #     "proto/kava/bep3",
    # )


if __name__ == "__main__":
    main()
