# A Python Client for the Kava Blockchain

## Developer Notes

- Poetry scripts exist for downloading the proto files and generating the python code from them.
- The generated files need to be in the root folder as the protobuf compiler for python create handle import statement properly. Alternative python proto compilers can fix this issue.
