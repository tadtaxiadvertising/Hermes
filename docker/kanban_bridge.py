"""One JSON request over a dedicated SSH key. Only the server selects the board."""
import json
import re
import subprocess
import sys

BOARDS = ("tad", "interpreters")


def command(board, request):
    if board not in BOARDS or not isinstance(request, dict):
        raise ValueError
    op = request.get("op")
    task = request.get("id", "")
    text = request.get("text", "")
    if not all(isinstance(x, str) for x in (op, task, text)):
        raise ValueError
    if op == "list" and set(request) == {"op"}:
        args = ["list", "--json"]
    elif op == "show" and set(request) == {"op", "id"} and re.fullmatch(r"t_[A-Za-z0-9_-]{1,90}", task):
        args = ["show", task, "--json"]
    elif op == "handoff" and set(request) == {"op", "id", "text"}:
        if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]{0,79}", task):
            raise ValueError
        if not text.strip() or len(text) > 2000 or not text.isprintable():
            raise ValueError
        args = ["create", "Handoff " + task, "--triage", "--idempotency-key",
                board + ":" + task, "--body=" + text, "--json"]
    else:
        raise ValueError
    return ["hermes", "kanban", "--board", board, *args]


def main(argv):
    if len(argv) != 2 or argv[1] not in BOARDS:
        raise ValueError
    mode, board = argv
    raw = sys.stdin.buffer.readline(16385)
    if len(raw) > 16384:
        raise ValueError
    req = json.loads(raw.decode("utf-8-sig"))
    cmd = command(board, req)
    if mode == "serve":
        return subprocess.run(cmd, stdin=subprocess.DEVNULL, timeout=60, check=False).returncode
    if mode == "send":
        ssh = ["ssh", "-T", "-oBatchMode=yes", "-oStrictHostKeyChecking=yes",
               "-oConnectTimeout=10", "hermes-" + board, "kanban"]
        return subprocess.run(ssh, input=json.dumps(req).encode() + b"\n", timeout=80, check=False).returncode
    raise ValueError


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
        sys.exit("Handoff failed: " + type(exc).__name__)
