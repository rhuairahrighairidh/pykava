"""Runs protoc with the gRPC plugin to generate messages and gRPC stubs."""

import glob
import pkg_resources
from grpc_tools import protoc

def main():
    # https://github.com/grpc/grpc/blob/9be868488f57244b2b710efbc0b1e9273de4d717/tools/distrib/python/grpcio_tools/grpc_tools/protoc.py#L171-L173
    proto_include = pkg_resources.resource_filename('grpc_tools', '_proto')

    protoFiles = glob.glob("proto/**/*.proto", recursive=True)

    protoc.main(
        [
            '', # not sure why this is needed
            '-Iproto',
            '-I{}'.format(proto_include),
            '--python_out=.',
            '--grpc_python_out=.',
        ]+protoFiles,
    )

if __name__ == '__main__':
    main()