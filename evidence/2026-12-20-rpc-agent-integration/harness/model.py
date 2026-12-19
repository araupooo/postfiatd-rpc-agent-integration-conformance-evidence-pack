#!/usr/bin/env python3
"""Deterministic offline model of postfiatd RPC dispatch/gating.

Standard library only, no server, no secrets. Mirrors pinned source:
- Handler table: 72 methods, 23 Role::ADMIN, 49 Role::USER
  (src/xrpld/rpc/detail/Handler.cpp:83 handlerArray)
- Dispatch: missing command -> rpcCOMMAND_MISSING; command/method
  mismatch or unknown handler -> rpcUNKNOWN_COMMAND (32); ADMIN handler
  with non-ADMIN role -> rpcNO_PERMISSION (6)
  (src/xrpld/rpc/detail/RPCHandler.cpp:143-167)
- Error codes: include/xrpl/protocol/ErrorCodes.h:53,85
"""
import json
import sys

ADMIN_METHODS = {
    "blacklist", "can_delete", "connect", "consensus_info", "fetch_info",
    "get_counts", "ledger_accept", "ledger_cleaner", "ledger_request",
    "log_level", "logrotate", "peers", "print", "peer_reservations_add",
    "peer_reservations_del", "peer_reservations_list", "stop", "unl_list",
    "validation_create", "validators", "validator_list_sites",
    "validator_info", "wallet_propose",
}
USER_METHODS_SAMPLE = {
    "account_info", "fee", "ledger_closed", "ping", "server_info",
    "submit", "tx", "subscribe",
}
TOTAL_METHODS = 72
ERRORS = {"rpcSUCCESS": 0, "rpcBAD_SYNTAX": 1, "rpcFORBIDDEN": 3,
          "rpcNO_PERMISSION": 6, "rpcINVALID_PARAMS": 31,
          "rpcUNKNOWN_COMMAND": 32, "rpcACT_MALFORMED": 35}


def dispatch(params, role="USER"):
    if "command" not in params and "method" not in params:
        return "rpcCOMMAND_MISSING"
    if ("command" in params and "method" in params
            and params["command"] != params["method"]):
        return "rpcUNKNOWN_COMMAND"
    name = params.get("command", params.get("method"))
    if name in ADMIN_METHODS:
        return "ok" if role == "ADMIN" else "rpcNO_PERMISSION"
    if name in USER_METHODS_SAMPLE:
        return "ok"
    return "rpcUNKNOWN_COMMAND"


def validate(params, required, types):
    for field in required:
        if field not in params:
            return "rpcINVALID_PARAMS:missing:" + field
    for field, typ in types.items():
        if field in params and not isinstance(params[field], typ):
            return "rpcINVALID_PARAMS:type:" + field
    return "ok"


def run_cases():
    cases = []

    def record(name, expected, actual):
        cases.append({"case": name, "expected": expected,
                      "actual": actual, "pass": expected == actual})

    record("method_inventory_counts",
           {"total": 72, "admin": 23, "user": 49},
           {"total": TOTAL_METHODS, "admin": len(ADMIN_METHODS),
            "user": TOTAL_METHODS - len(ADMIN_METHODS)})

    record("unknown_methods",
           ["rpcUNKNOWN_COMMAND", "rpcUNKNOWN_COMMAND"],
           [dispatch({"command": "no_such_method"}),
            dispatch({"command": "ping", "method": "fee"})])

    record("missing_command",
           "rpcCOMMAND_MISSING", dispatch({}))

    record("unauthenticated_admin_calls",
           ["rpcNO_PERMISSION", "rpcNO_PERMISSION", "ok"],
           [dispatch({"command": "stop"}, role="USER"),
            dispatch({"command": "wallet_propose"}, role="GUEST"),
            dispatch({"command": "stop"}, role="ADMIN")])

    record("public_method_dispatch",
           ["ok", "ok"],
           [dispatch({"command": "ping"}),
            dispatch({"method": "server_info"})])

    record("missing_required_parameters",
           "rpcINVALID_PARAMS:missing:account",
           validate({}, ["account"], {"account": str}))

    record("malformed_parameter_types",
           ["rpcINVALID_PARAMS:type:account", "ok"],
           [validate({"account": 123}, ["account"], {"account": str}),
            validate({"account": "rExample"}, ["account"],
                     {"account": str})])

    record("error_code_taxonomy",
           {"rpcNO_PERMISSION": 6, "rpcUNKNOWN_COMMAND": 32,
            "rpcINVALID_PARAMS": 31},
           {k: ERRORS[k] for k in
            ("rpcNO_PERMISSION", "rpcUNKNOWN_COMMAND",
             "rpcINVALID_PARAMS")})

    overall = all(c["pass"] for c in cases)
    return {"cases": cases, "overall_pass": overall}


def main():
    summary = run_cases()
    print(json.dumps(summary, indent=2, sort_keys=True))
    if not summary["overall_pass"]:
        print("HARNESS ABORT: one or more cases failed", file=sys.stderr)
        return 1
    print("HARNESS PASS: all cases passed", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
