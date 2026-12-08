# SWE-agent: read the route's own facts into the model registry

- Upstream: `SWE-agent/SWE-agent`, model config per
  https://swe-agent.com/latest/reference/model_config (`GenericAPIModelConfig`
  carries `max_input_tokens`/`max_output_tokens` and an optional
  `litellm_model_registry` file for models outside LiteLLM's registry).
- Deliverables: `client/check.ts` (reference client, bun/node, no dependencies)
  and `server/` (a listing item whose `describedby` carries a model-layer
  facts document inline, contract H4 — the spec repo's OpenAI example listing
  reused as the fixture).
- Integration point: building the model registry entry / token limits for a
  served model — facts `limit.context` maps to `max_input_tokens` and
  `limit.output` to `max_output_tokens`, under explicit config overrides
  (contract C4).
- Behavior: decode `describedby` data, verify size and sha256 over the exact
  bytes, read limits type-checked; any failure is a warning and behavior is
  unchanged (C1-C5).
- Verification: `bun client/check.ts server/listing.json gpt-6.1-sol` prints
  `{"model":"gpt-6.1-sol","layer":"model","context":1050000,"output":128000}`
  with digest and size verified. Not wired into a SWE-agent checkout; the
  checker is the contract logic the registry-building path would call.
