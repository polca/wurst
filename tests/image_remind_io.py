import numpy as np
import pytest

from wurst import IMAGE, REMIND

COMMA_SEPARATED = """real main.EMISPFC_reg[2,3](t) = [
2020,0.1,0.2,0.3,0.4,0.5,0.6,
2030,0.7,0.8,0.9,1.0,1.1,1.2e+01
]{};
"""
SPACE_SEPARATED = """! File Unit=kg C/GJ; Label=Emission factors
real main.EMISPFC_reg[2,3](t) = [
2020
  0.1  0.2  0.3
  0.4  0.5  0.6
2030
  0.7  0.8  0.9
  1.0  1.1  {}
];
"""


@pytest.fixture(params=[IMAGE, REMIND], ids=["IMAGE", "REMIND"])
def load(request, tmp_path):
    def func(text):
        filepath = tmp_path / "EMISPFC_reg.out"
        filepath.write_text(text)
        return request.param.load_image_data_file(filepath)

    return func


@pytest.mark.parametrize(
    "text", [COMMA_SEPARATED.format(""), SPACE_SEPARATED.format("1.2e+01")]
)
def test_load_image_data_file(load, text):
    output = load(text)
    assert output.years.tolist() == [2020, 2030]
    assert output.data.shape == (2, 3, 2)
    assert np.allclose(output.data[:, :, 0], [[0.1, 0.2, 0.3], [0.4, 0.5, 0.6]])
    assert np.allclose(output.data[:, :, 1], [[0.7, 0.8, 0.9], [1.0, 1.1, 12.0]])


@pytest.mark.parametrize(
    "text",
    [
        # As Python code, these give the same table as above
        COMMA_SEPARATED.format(" + [print('code')][1:]"),
        SPACE_SEPARATED.format("max(12.0,1.0)"),
        COMMA_SEPARATED.format("").replace("[2,3]", "[2,abs(-3)]"),
    ],
)
def test_file_content_is_not_evaluated(load, text):
    with pytest.raises(ValueError, match="malformed node or string"):
        load(text)
