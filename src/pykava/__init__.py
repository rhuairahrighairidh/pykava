import requests
from urllib.parse import urljoin
import datetime

import pandas as pd

RPC_URL = "https://rpc.data.kava.io"
API_URL = "https://api.data.kava.io"

def searchBlockResults(query_string, rpc_url=RPC_URL):
    """
    query_string must include quotes, eg '"auction_close.auction_id=17267"'
    """
    search = urljoin(rpc_url, "block_search")
    return requests.get(
        search,
        params={"query": query_string},
    ).json()['result']['blocks']
    
def getLatestBlockHeight(rpc_url=RPC_URL):
    status_url = urljoin(rpc_url, "status")
    return int(requests.get(status_url).json()['result']['sync_info']['latest_block_height'])

def getLatestBlockHeightAndTime(rpc_url=RPC_URL):
    status_url = urljoin(rpc_url, "status")
    req = requests.get(status_url).json()['result']['sync_info']
    return (
        int(req['latest_block_height']),
        pd.to_datetime(req['latest_block_time']),
    )

def responseIsSuccess(response):
    return response.ok and not response.json().get("code")

def fetchStoreObject(path, objectName, height, url=API_URL):
    """
    Fetch store object from the grpc rest api.
    """
    resp = requests.get(
                urljoin(url, path),
                headers={"x-cosmos-block-height": str(height)},
            )
    resp.raise_for_status()
    c = resp.json().get("code")
    if c:
        raise Exception(f"request errored with code {c}")
    return resp.json()[objectName]

def fetchStoreObjects(path, objectName, height, url=API_URL, debug=False):
    """
    fetch store objects from the grpc rest api.
    It iterates through pages, retrying on failures. It only supports paginated queries, not keyed pages.
    """
    LIMIT = 500 # max to fetch per request, server normally limits max size of this value
    nextOffset = 0 # item index to fetch from
    
    retries = 5 # number of retries per request

    data = []

    while True:
        for i in range(retries):
            resp = requests.get(
                urljoin(url, path),
                params={
                    'pagination.limit': LIMIT,
                    'pagination.offset': nextOffset,
                },
                headers={"x-cosmos-block-height": str(height)},
            )
            if responseIsSuccess(resp):
                break
            elif i == retries-1:
                print(path, resp.status_code, resp.reason)
                raise Exception("too many retries")

            if debug:
                print(f"retrying after {i+1} fails")
            
        resData = resp.json()

        data += resData[objectName]
        if debug:
            print(f"fetched {len(data)} total objects")
            
        returnedNumObjects =  len(resData[objectName])
        if returnedNumObjects < LIMIT:
            # no more to fetch
            # also exits here if limit is capped by server, TODO handle
            return data
        
        # otherwise more data to fetch, so go to next page
        nextOffset += returnedNumObjects

import datetime
import re
from functools import lru_cache

def findClosestBlockByTime(target_time, rpc_url=RPC_URL):
    """
    Binary search to find the block height with time closest to target_time.
    
    Args:
        target_time (str): ISO 8601 time string (e.g. '2023-01-01T00:00:00Z')
        rpc_url (str): The RPC URL to use, defaults to RPC_URL
        
    Returns:
        int: Block height with time closest to target_time
    """
    # Get latest block height
    latest_height = getLatestBlockHeight(rpc_url)
    
    # Normalize and parse target time
    target_datetime = parse_iso_time(target_time)
    
    # Set search boundaries
    low = 1
    high = latest_height
    
    closest_height = None
    closest_time_diff = float('inf')
    
    # Binary search with early termination
    while low <= high:
        mid = (low + high) // 2
        
        # Fetch the block at current height
        block = fetchStoreObject(f"cosmos/base/tendermint/v1beta1/blocks/{mid}", 'block', latest_height)
        
        # Parse block time
        block_datetime = parse_iso_time(block['header']['time'])
        print(f"fetched height {mid} and got {block_datetime}")
        
        # Calculate time difference
        time_diff = abs((block_datetime - target_datetime).total_seconds())
        
        # Early termination if exact match found
        if time_diff == 0:
            return mid
        
        # Update closest block if this one is closer
        if time_diff < closest_time_diff:
            closest_time_diff = time_diff
            closest_height = mid
        
        # Decide which half to search next
        if block_datetime < target_datetime:
            low = mid + 1
        else:
            high = mid - 1
    
    return closest_height


@lru_cache(maxsize=128)
def parse_iso_time(time_str):
    """
    Parse ISO 8601 time string to datetime, handling various formats.
    
    Args:
        time_str (str): ISO 8601 time string
        
    Returns:
        datetime: Parsed datetime object with timezone info
    """
    # Normalize time string
    if time_str.endswith('Z'):
        time_str = time_str[:-1] + '+00:00'
    
    # Truncate nanoseconds to microseconds
    time_str = re.sub(r'(\.\d{6})\d+', r'\1', time_str)
    
    try:
        return datetime.datetime.fromisoformat(time_str)
    except ValueError as e:
        # More robust error handling
        raise ValueError(f"Invalid time format: {time_str}. Error: {str(e)}")


def getBlockTimeByHeight(height, rpc_url=RPC_URL):
    """
    Get the timestamp of a block at a specific height.
    
    Args:
        height (int): Block height
        rpc_url (str): The RPC URL to use
        
    Returns:
        datetime: Block timestamp as datetime object
    """
    block = fetchStoreObject(f"cosmos/base/tendermint/v1beta1/blocks/{height}", 'block', getLatestBlockHeight(rpc_url))
    return parse_iso_time(block['header']['time'])
        
def price_coingecko(asset):
    """
    fetch the price of an asset from coin gecko
    
    asset is the on chain denom
    """
    
    if asset == 'busd':
        return 1.0
    
    # conversion from kava denoms to coin gecko IDs
    # Note, some are best guess interpretations: eg binance bitcoin is mapped to real bitcoin
    symbolToID = {
        "ukava": "kava",
        "hard": "kava-lend",
        "usdx": "usdx",
        "swp": "kava-swap",
        
        "ibc/27394FB092D2ECCD56123C74F36E4C1F926001CEADA9CA97EA622B25F41E5EB2": "cosmos",
        "ibc/B448C0CA358B958301D328CCDC5D5AD642FC30A6D3AE106FF721DB315F3DDE5C": "terrausd",
        "ibc/799FDD409719A1122586A629AE8FCA17380351A51C1F47A80A1B8E7F2A491098": "akash-network",
        "ibc/B8AF5D92165F35AB31F3FC7C7B444B9D240760FA5D406C49D24862BD0284E395": "terra-luna", # terra classic

        "erc20/axelar/usdc": "usd-coin",
        "erc20/multichain/usdc": "usd-coin",
        "erc20/multichain/usdt": "tether",
        "erc20/tether/usdt": "tether",
        "erc20/multichain/wbtc": "wrapped-bitcoin", # should be 0 after the shutdown
        "erc20/axelar/wbtc": "wrapped-bitcoin",
        "erc20/bitgo/wbtc": "wrapped-bitcoin",
        "erc20/meson/mbtc": "merlin-s-seal-btc", # not sure what merlin btc is eq
        
        "btc": "bitcoin",
        "btcb": "binance-bitcoin",
        "hbtc": "bitcoin",
        "bnb": 'binancecoin',
        "xrpb": 'ripple',
    }
    ID = symbolToID[asset]

    response = requests.get(f"https://api.coingecko.com/api/v3/simple/price?ids={ID}&vs_currencies=usd")
    response.raise_for_status() # catch any errors such as hitting rate limits
    
    return float(response.json()[ID]['usd'])


KAVA_COIN_UNITS = {
        "ukava": 6,
        "hard": 6,
        "usdx": 6,
        "swp": 6,
        
        "ibc/27394FB092D2ECCD56123C74F36E4C1F926001CEADA9CA97EA622B25F41E5EB2": 6, # atom
        "ibc/B448C0CA358B958301D328CCDC5D5AD642FC30A6D3AE106FF721DB315F3DDE5C": 6, # ust
        "ibc/799FDD409719A1122586A629AE8FCA17380351A51C1F47A80A1B8E7F2A491098": 6, # akt
        "ibc/B8AF5D92165F35AB31F3FC7C7B444B9D240760FA5D406C49D24862BD0284E395": 6, # uluna (lunc)
        "ibc/0471F1C4E7AFD3F07702BEF6DC365268D64570F7C1FDC98EA6098DD6DE59817B": 6, # osmo

        "erc20/axelar/usdc": 6,
        "erc20/multichain/usdc": 6,
        "erc20/multichain/usdt": 6,
        "erc20/multichain/wbtc": 8,
        "erc20/axelar/wbtc": 8,
        "erc20/tether/usdt": 6,
        "erc20/bitgo/wbtc": 8,
        "erc20/meson/mbtc": 18,
        
        "busd": 8,
        "btcb": 8,
        "xrpb": 8,
        "bnb": 8,
    
        "hbtc": 8,
    }

def convertFromBaseUnits(denom, amount):
    """Convert a raw amount of coins to their reported amount."""
    return amount * 10**(-1*KAVA_COIN_UNITS[denom])

IBC_DENOMS_SIMPLIFIED = { # manually verified to be the "real" versions
        "ibc/27394FB092D2ECCD56123C74F36E4C1F926001CEADA9CA97EA622B25F41E5EB2": "atom",
        "ibc/B448C0CA358B958301D328CCDC5D5AD642FC30A6D3AE106FF721DB315F3DDE5C": "ust",
        "ibc/799FDD409719A1122586A629AE8FCA17380351A51C1F47A80A1B8E7F2A491098": "akt",
        "ibc/B8AF5D92165F35AB31F3FC7C7B444B9D240760FA5D406C49D24862BD0284E395": "luna",
        "ibc/0471F1C4E7AFD3F07702BEF6DC365268D64570F7C1FDC98EA6098DD6DE59817B": "osmo",
    }

BEP3_DENOMS_SIMPLIFIED = {
    "BNB": "bnb",
    "BTCB-1DE": "btcb",
    "BUSD-BD1": "busd",
    "XRP-BF2": "xrpb",
}

def convertIfIBCDenom(ibcDenom):
    """
    Convert an ibc denom into a simplified shorter name.
    If the denom isn't recognised, it is returned unmodified.
    """
    return IBC_DENOMS_SIMPLIFIED.get(ibcDenom, ibcDenom) # return itself if not found

class Coins:
    
    def __init__(self, coins_list=[]):
        self.coins = {}
        for coin_dict in coins_list:
            self.coins[coin_dict['denom']] = int(coin_dict['amount'])

    @classmethod
    def from_dict(cls, denom_to_value_dict):
        instance = cls()
        instance.coins = denom_to_value_dict
        return instance

    @classmethod
    def from_string(cls, coins_string):
        """
        Convert a string like "234234ukava,23usdx" into a coins object
        """
            
        result = {}
        
        # Split the string by commas
        coin_list = coins_string.split(',')
        
        for coin in coin_list:
            if not coin:  # Skip empty entries
                continue
                
            import re
            match = re.match(r'^(\d+)([a-zA-Z][a-zA-Z0-9]+)$', coin)
            
            if not match:
                raise ValueError(f"Invalid coin format: '{coin}'. Expected format: '100ukava'")
                
            amount, denom = match.groups()
            result[denom] = int(amount)
                
        instance = cls()
        instance.coins = result
        return instance

    def __getitem__(self, denom):
        try:
            return self.coins[denom]
        except KeyError:
            return 0

    def __add__(self, other):
        if not isinstance(other, Coins):
            raise TypeError("Unsupported operand type for +")
        
        result = self.coins.copy()
        for denom, value in other.coins.items():
            if denom in result:
                result[denom] += value
            else:
                result[denom] = value
        return Coins.from_dict(result) 

    def __mul__(self, other):
        if not isinstance(other, int):
            raise TypeError("Unsupported operand type for *")
        
        result = self.coins.copy()
        for denom, value in self.coins.items():
            result[denom] = value * other

        return Coins.from_dict(result) 

    def __sub__(self, other):
        if not isinstance(other, Coins):
            raise TypeError("Unsupported operand type for -")
        return self + (other * -1)

    def swap_denoms(self, denoms_map):
        result = {}
        for denom, value in self.coins.items():
            new_denom = denoms_map.get(denom, denom) # default to same denom if not found
            result[new_denom] = value
        return Coins().from_dict(result)

    def __str__(self):
        return ",".join(
            [f"{amount}{denom}"for denom, amount in sorted(self.coins.items())],
        )

    def __repr__(self):
        return self.__str__()