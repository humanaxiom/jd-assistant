"""The chat model must be in GPU memory before a producer pass runs (HR-343).

MEASURED 2026-11-21: the inference host loaded ``gpt-oss:120b`` with ``size_vram: 0``,
on CPU. It still answered, so nothing failed. The v11 pass sat 80 minutes with no draft
and no error, every request waiting out the client's timeout. Since HR-342 a request
gives up after 300 s, so a pass on a CPU host no longer stalls: it FAILS clusters, and a
failed rewrite refreshes the draft from the deterministic merge, replacing any prose an
earlier pass wrote. So the pass must refuse to start on such a host.

The guard reads ``size`` and ``size_vram`` for the LOADED model from Ollama's
``/api/ps`` (the same metadata call as the HR-341 window check), loading the model with
a one-token request first if it is not running. Too small a share in GPU memory, or one
that cannot be read, refuses the pass.

The ``AsyncOpenAI`` and the ``/api/ps`` reader are plain fakes (ADR-003).
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from types import SimpleNamespace
from typing import Any
from unittest.mock import AsyncMock

import pytest

from src.jd_bank.canonical.__main__ import _check_inference_host
from src.jd_bank.llm.client import (
    ChatClient,
    ContextWindowTooSmallError,
    InferenceHostUnfitError,
    ModelNotOnGpuError,
)
from src.jd_core.rules import get_rules

_MODEL = "gpt-oss:120b"
_SIZE = 65_000_000_000
_WINDOW = 32768


def _fake_openai(create: AsyncMock) -> SimpleNamespace:
    return SimpleNamespace(
        chat=SimpleNamespace(completions=SimpleNamespace(create=create)),
        close=AsyncMock(),
    )


def _response() -> SimpleNamespace:
    return SimpleNamespace(
        choices=[
            SimpleNamespace(
                index=0, message=SimpleNamespace(content="{}"), finish_reason="stop"
            )
        ],
        usage=None,
    )


def _entry(
    *, size: Any = _SIZE, size_vram: Any = _SIZE, name: str = _MODEL
) -> dict[str, Any]:
    return {
        "name": name,
        "context_length": _WINDOW,
        "size": size,
        "size_vram": size_vram,
    }


def _client(
    *listings: Sequence[Mapping[str, Any]], model: str = _MODEL
) -> tuple[ChatClient, AsyncMock, AsyncMock]:
    ps = AsyncMock(side_effect=list(listings))
    create = AsyncMock(return_value=_response())
    client = ChatClient(
        client=_fake_openai(create),
        rules=get_rules(),
        model=model,
        loaded_models=ps,
    )
    return client, ps, create


# --- the knob ----------------------------------------------------------------------


def test_the_minimum_gpu_share_is_rulebook_data_and_ships_whole() -> None:
    """1.0: all of the model in GPU memory, the only state measured to work (the v11
    pass log: ~44 tok/s generation fully on GPU; nothing at all at ``size_vram: 0``)."""
    assert get_rules().rewrite.min_vram_fraction == 1.0


# --- the check ---------------------------------------------------------------------


@pytest.mark.asyncio
async def test_a_model_wholly_in_gpu_memory_passes_without_inference() -> None:
    client, _, create = _client([_entry()])

    assert await client.assert_on_gpu(1.0) == 1.0
    assert create.await_count == 0  # metadata only: the shared host does no work


@pytest.mark.asyncio
async def test_a_model_on_cpu_refuses_the_pass() -> None:
    """THE 2026-11-21 shape: loaded, answering, and wholly on CPU."""
    client, _, _ = _client([_entry(size_vram=0)])

    with pytest.raises(ModelNotOnGpuError) as caught:
        await client.assert_on_gpu(1.0)

    message = str(caught.value)
    assert _MODEL in message and "0%" in message and "100%" in message
    assert "min_vram_fraction" in message and "HR-343" in message
    assert caught.value.fraction == 0.0


@pytest.mark.asyncio
async def test_a_model_partly_offloaded_to_cpu_refuses_a_whole_gpu_bar() -> None:
    client, _, _ = _client([_entry(size_vram=_SIZE // 2)])

    with pytest.raises(ModelNotOnGpuError):
        await client.assert_on_gpu(1.0)


@pytest.mark.asyncio
async def test_a_lower_bar_admits_a_partly_offloaded_model() -> None:
    """The knob is honoured, not just the default: half on GPU passes a 0.5 bar."""
    client, _, _ = _client([_entry(size_vram=_SIZE // 2)])

    assert await client.assert_on_gpu(0.5) == 0.5


@pytest.mark.asyncio
async def test_another_models_placement_does_not_vouch_for_ours() -> None:
    client, _, create = _client(
        [_entry(name="gemma4:26b")],
        [_entry(name="gemma4:26b"), _entry(size_vram=0)],
    )

    with pytest.raises(ModelNotOnGpuError):
        await client.assert_on_gpu(1.0)
    assert create.await_count == 1
    assert create.await_args.kwargs["max_tokens"] == 1  # the load costs one token


@pytest.mark.asyncio
async def test_a_model_that_is_not_loaded_is_loaded_then_read() -> None:
    client, _, create = _client([], [_entry()])

    assert await client.assert_on_gpu(1.0) == 1.0
    assert create.await_count == 1


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "entry",
    [
        {"name": _MODEL},
        _entry(size=None),
        _entry(size=0),
        _entry(size_vram="65000000000"),
        _entry(size=True, size_vram=True),
    ],
    ids=["no-sizes", "no-size", "zero-size", "not-a-number", "a-bool"],
)
async def test_a_placement_that_cannot_be_read_refuses_the_pass(
    entry: dict[str, Any],
) -> None:
    """Assuming the GPU is exactly the assumption that cost 80 minutes."""
    client, _, _ = _client([entry], [entry])

    with pytest.raises(ModelNotOnGpuError, match="did not report"):
        await client.assert_on_gpu(1.0)


def test_both_host_refusals_share_one_base_the_producer_catches() -> None:
    assert issubclass(ModelNotOnGpuError, InferenceHostUnfitError)
    assert issubclass(ContextWindowTooSmallError, InferenceHostUnfitError)


# --- before a pass and at every checkpoint ------------------------------------------


@pytest.mark.asyncio
async def test_a_pass_on_a_cpu_host_is_refused_even_with_a_big_window() -> None:
    """The window check alone passed on 2026-11-21 once the window was raised; the
    model was still on CPU. The pass check must ask both questions."""
    rewrite, _, _ = _client([_entry(size_vram=0)], [_entry(size_vram=0)])

    with pytest.raises(ModelNotOnGpuError):
        await _check_inference_host(rewrite, None, get_rules())


@pytest.mark.asyncio
async def test_a_pass_on_a_healthy_host_proceeds() -> None:
    rewrite, ps, create = _client([_entry()], [_entry()])

    await _check_inference_host(rewrite, rewrite, get_rules())

    assert ps.await_count == 2  # window + placement, once: the audit shares the model
    assert create.await_count == 0


@pytest.mark.asyncio
async def test_a_different_audit_model_on_cpu_is_refused_too() -> None:
    rewrite, _, _ = _client([_entry()], [_entry()])
    audit, _, _ = _client(
        [_entry(name="gpt-oss:20b")],
        [_entry(name="gpt-oss:20b", size_vram=0)],
        model="gpt-oss:20b",
    )

    with pytest.raises(ModelNotOnGpuError):
        await _check_inference_host(rewrite, audit, get_rules())
