"""The frozen acceptance path must use the same parent dispatch as the app."""
import os
from unittest.mock import patch

import pytest

from reupmain.core.release_smoke import run_translation_smoke


def test_translation_acceptance_cannot_run_against_normal_user_runtime():
    with patch.dict(os.environ, {"REUPMAIN_SMOKE_TEST": "0"}):
        with pytest.raises(RuntimeError, match="isolated"):
            run_translation_smoke("full")


@pytest.mark.parametrize("model,device", [("full", "gpu"), ("q4", "cpu")])
def test_translation_acceptance_runs_core_dispatch_and_shutdown(model, device):
    with (
        patch("reupmain.core.hardware.configure_processing_device") as configure_device,
        patch("reupmain.core.hardware.configure_translation_model") as configure_model,
        patch("reupmain.services.resource_packs.ResourcePackManager") as manager,
        patch("reupmain.services.translation._worker_command", return_value=["ReupMainEngine.exe", "--hymt2-worker"]),
        patch("reupmain.services.translation._translate_with_hymt2_worker", return_value=["Xin chào, bạn khỏe không?"]) as translate,
        patch("reupmain.services.translation.shutdown_hymt2_worker") as shutdown,
    ):
        manager.return_value.missing_packs.return_value = []
        result = run_translation_smoke(model)
        assert result["ok"]
        configure_device.assert_called_once_with(device)
        configure_model.assert_called_once_with(model)
        manager.return_value.missing_packs.assert_called_once_with("translation", {"device": device, "translation_model": model})
        translate.assert_called_once()
        shutdown.assert_called_once()
