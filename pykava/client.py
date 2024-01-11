import grpc
from kava.pricefeed.v1beta1 import query_pb2, query_pb2_grpc

def run_example():
    with grpc.insecure_channel('localhost:9090') as channel:
        
        stub = query_pb2_grpc.QueryStub(channel)
        
        req = query_pb2.QueryPriceRequest(market_id="bnb:usd")
        print(stub.Price(req))

        req = query_pb2.QueryOraclesRequest()
        req.market_id = "kava:usd:30"
        print(stub.Oracles(req))

if __name__ == "__main__":
    run_example()