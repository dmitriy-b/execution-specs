import pytest
import requests

def pytest_addoption(parser: pytest.Parser) -> None:
    group = parser.getgroup("spamoor", "Spamoor load generation tool options")
    group.addoption("--spamoor-endpoint", "--rpc-url", dest="spamoor_endpoint", default="http://localhost:8545", help="RPC endpoint")
    group.addoption("--spamoor-count", "--transactions-count", dest="spamoor_count", type=int, default=10, help="Number of txs")
    group.addoption("--spamoor-throughput", type=float, default=1.0, help="Txs per slot/second multiplier")
    group.addoption("--spamoor-basefee", type=int, default=None, help="Basefee override in wei")
    group.addoption("--spamoor-amount", type=int, default=1000000000000000000, help="Amount in wei")
    group.addoption("--spamoor-from", type=str, default=None, help="Sender address")
    group.addoption("--spamoor-private-key", type=str, default=None, help="Private key for signing")

def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line("markers", "spamoor: Run spamoor load generation tests")

@pytest.fixture(scope="session")
def spamoor_config(request):
    return {
        "endpoint": request.config.getoption("spamoor_endpoint"),
        "count": request.config.getoption("spamoor_count"),
        "throughput": request.config.getoption("--spamoor-throughput"),
        "basefee": request.config.getoption("--spamoor-basefee"),
        "amount": request.config.getoption("--spamoor-amount"),
        "from_addr": request.config.getoption("--spamoor-from"),
        "private_key": request.config.getoption("--spamoor-private-key"),
    }

@pytest.fixture(scope="session")
def spamoor_rpc_client(spamoor_config):
    endpoint = spamoor_config["endpoint"]
    def rpc_call(method, params):
        try:
            payload = {"jsonrpc": "2.0", "method": method, "params": params, "id": 1}
            resp = requests.post(endpoint, json=payload, timeout=5)
            resp.raise_for_status()
            return resp.json().get("result")
        except Exception:
            return None
    return rpc_call
