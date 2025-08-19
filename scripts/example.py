import asyncio
import pykava.proto.cosmos.bank.v1beta1 as bank
from grpclib.client import Channel


async def run_example():
    channel = Channel(host="grpc.data.kava.io", port=443, ssl=True)
    bankService = bank.QueryStub(channel)

    res = await bankService.all_balances(
        bank.QueryAllBalancesRequest("kava1me2recm86t27c24q0kple0cdd5jlglqnqz9l3t"),
        metadata={"x-cosmos-block-height": "5000000"},
    )

    channel.close()

    print(res.to_dict())


if __name__ == "__main__":
    loop = asyncio.get_event_loop()
    loop.run_until_complete(run_example())
    loop.close()
