# Postfiatd RPC agent-integration conformance evidence pack

Date: 2026-12-20
Pinned public source: postfiatorg/postfiatd commit
`0085a1ff885d6a446369cf73a4430f75af22be55`.

Labels: **verified** = exercised by the local harness model or read directly
from pinned source; **documented-only** = stated in source/docs, not
exercised; **unproven** = not established here, no claim made.

## RPC surface map

| Area | Pinned source | Finding | Label |
|---|---|---|---|
| RPC registration | `src/xrpld/rpc/detail/Handler.cpp:83` (`handlerArray`), `src/xrpld/rpc/detail/Handler.h` (`struct Handler { name_, valueMethod_, role_, condition_, minApiVer_, maxApiVer_ }`, `getHandler`, `getHandlerNames`) | 72 registered methods: 23 `Role::ADMIN`, 49 `Role::USER` (counted from the pinned table; harness `method_inventory_counts`) | verified |
| dispatch | `src/xrpld/rpc/detail/RPCHandler.cpp:143-167` | missing command/method → `rpcCOMMAND_MISSING`; command≠method → `rpcUNKNOWN_COMMAND`; unknown handler → `rpcUNKNOWN_COMMAND`; then admin gate, then condition check | verified (local model) |
| admin gating | `src/xrpld/rpc/Role.h` (`enum class Role { GUEST, USER, IDENTIFIED, ADMIN, PROXY, FORBID }`, `requestRole` with `admin_user`/`admin_password`); `RPCHandler.cpp:166-167` | ADMIN handler + non-ADMIN role → `rpcNO_PERMISSION` (6). Admin methods include `stop`, `connect`, `peers`, `wallet_propose`, `validation_create`, `ledger_accept`, `unl_list`, `validators` (full 23 in harness) | verified (local model); credential verification documented-only |
| parameter validation | per-handler validation under `src/xrpld/rpc/handlers/`; `include/xrpl/protocol/ErrorCodes.h` (`rpcINVALID_PARAMS = 31`, `rpcACT_MALFORMED = 35`) | missing/mistyped parameters surface as invalid-params class errors; exact per-method schemas vary by handler | verified (local model for the generic contract); per-method schemas documented-only |
| error handling | `include/xrpl/protocol/ErrorCodes.h:40-95` | taxonomy: success 0, bad syntax 1, forbidden 3, no permission 6, not ready 13, amendment blocked 14, ledger-state 15-22, malformed command 31-33, bad parameter 35+ | verified (source text + harness `error_code_taxonomy`) |

## Negative cases

| Case | Harness case | Expected vs actual | Citation | Label |
|---|---|---|---|---|
| unknown methods | `unknown_methods` | unknown name and command/method mismatch both `rpcUNKNOWN_COMMAND` | `RPCHandler.cpp:151,164` | verified (local model) |
| missing required parameters | `missing_required_parameters`, `missing_command` | `rpcINVALID_PARAMS:missing:account`; no command → `rpcCOMMAND_MISSING` | `RPCHandler.cpp:143-145`; `ErrorCodes.h` rpcINVALID_PARAMS=31 | verified (local model) |
| unauthenticated admin calls | `unauthenticated_admin_calls` | USER/GUEST → `rpcNO_PERMISSION`; ADMIN → ok | `RPCHandler.cpp:166-167`; `Role.h` requestRole | verified (local model) |
| malformed parameter types | `malformed_parameter_types` | numeric account → type error; string account ok | `ErrorCodes.h` rpcINVALID_PARAMS=31, rpcACT_MALFORMED=35 | verified (local model) |

Positive dispatch (`public_method_dispatch`) and inventory/error-taxonomy
cases also pass; 8 cases total in `logs/harness.json`, overall_pass true,
non-zero exit on failure.

## What this does not prove

- No live server was run: actual responses, WebSocket subscription behavior,
  rate limiting/resource-manager behavior, and credential checking are
  unproven.
- Per-method parameter schemas were not exhaustively audited; only the
  generic dispatch/gating/error contract was modeled.
- API-version gating (`minApiVer_`/`maxApiVer_`, beta API flag) is
  documented-only here.
- No production or broader security claim is made.
