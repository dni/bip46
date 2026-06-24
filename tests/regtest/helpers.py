import json
from subprocess import PIPE, Popen, TimeoutExpired

# container name: project=regtest (from directory name), service=bitcoind
_BITCOIN_CLI = [
    "docker", "exec", "regtest-bitcoind-1",
    "bitcoin-cli",
    "--rpccookiefile=/root/.bitcoin/regtest/.cookie",
    "-regtest",
]


def _run(cmd: list[str]) -> str:
    proc = Popen(cmd, stdout=PIPE, stderr=PIPE)
    try:
        stdout, stderr = proc.communicate(timeout=30)
    except TimeoutExpired:
        proc.kill()
        proc.communicate()
        raise
    out = stdout.decode().strip()
    err = stderr.decode().strip()
    assert proc.returncode == 0, f"command failed: {cmd}\n{err}"
    return out


def _run_json(cmd: list[str]) -> dict | list:
    return json.loads(_run(cmd))


def bitcoin_cli(*args: str) -> str:
    return _run(_BITCOIN_CLI + list(args))


def bitcoin_cli_json(*args: str) -> dict | list:
    return _run_json(_BITCOIN_CLI + list(args))


def mine_blocks(n: int = 1) -> None:
    bitcoin_cli("-generate", str(n))


def get_new_address() -> str:
    return bitcoin_cli("getnewaddress", "bech32")


def fund_address(address: str, sats: int) -> str:
    btc = sats / 100_000_000
    return bitcoin_cli("sendtoaddress", address, f"{btc:.8f}")
