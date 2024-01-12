import glob
import subprocess

proto_source_dir = "./proto"
output_dir = "pykava/proto"

protoFiles = glob.glob(f"{proto_source_dir}/**/*.proto", recursive=True)

command = [
    "protoc",
    f"-I={proto_source_dir}",
    f"--python_betterproto_out={output_dir}",
] + protoFiles

if __name__ == "__main__":
    subprocess.run(command, check=True)
