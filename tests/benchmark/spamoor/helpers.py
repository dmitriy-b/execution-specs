from typing import List, Optional, Callable, Any, Dict

def build_eoatx_transactions(
    count: int,
    throughput: float,
    amount: int = 0,
    basefee: Optional[int] = None,
    from_addr: Optional[str] = None,
    private_key: Optional[str] = None,
    rpc_client: Optional[Callable[[str, List[Any]], Any]] = None
) -> List[Dict[str, Any]]:
    if count <= 0:
        return []

    nonce = None
    if from_addr and rpc_client:
        resp = rpc_client("eth_getTransactionCount", [from_addr, "pending"])
        if isinstance(resp, str) and resp.startswith("0x"):
            nonce = int(resp, 16)

    base_fee_per_gas = basefee
    if base_fee_per_gas is None and rpc_client:
        bf_resp = rpc_client("eth_feeHistory", ["0x1", "latest", []])
        if bf_resp and "baseFeePerGas" in bf_resp and bf_resp["baseFeePerGas"]:
            try:
                base_fee_per_gas = int(bf_resp["baseFeePerGas"][-1], 16)
            except ValueError:
                pass

    if base_fee_per_gas is None:
        base_fee_per_gas = 1_000_000_000

    max_fee_per_gas = int(base_fee_per_gas * (1.0 + throughput))
    max_priority_fee_per_gas = 1_000_000_000

    to_addr = "0x0000000000000000000000000000000000000000"
    txs = []
    for i in range(count):
        tx = {
            "type": 2,
            "to": to_addr,
            "value": amount,
            "data": "",
            "gas": 21000,
            "maxFeePerGas": max_fee_per_gas,
            "maxPriorityFeePerGas": max_priority_fee_per_gas,
            "chainId": 1,
            "accessList": [],
        }
        if nonce is not None:
            tx["nonce"] = nonce + i
        txs.append(tx)
    return txs
