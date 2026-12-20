from scripts.qualify_segmentation_architectures import qualify as qualify_segmentation
from scripts.qualify_spectral_spatial_control import qualify as qualify_spatial


def test_spatial_control_is_capacity_matched_and_reconstructs_input():
    result = qualify_spatial()
    assert result["status"] == "passed"
    assert result["same_total_and_trainable_capacity"]
    assert len({tuple(row["band_shape"]) for row in result["controls"]}) == 1


def test_segmentation_architectures_pass_synthetic_qualification():
    result = qualify_segmentation()
    assert result["status"] == "passed"
    assert [row["architecture"] for row in result["architectures"]] == [
        "compact_unet_8",
        "unet_gn16",
        "deeplabv3plus_r18_os16",
    ]
    assert result["pretrained_weights_downloaded"] is False
