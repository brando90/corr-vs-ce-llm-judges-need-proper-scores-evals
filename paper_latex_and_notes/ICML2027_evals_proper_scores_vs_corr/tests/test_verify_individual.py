"""A changed digit, reversed direction or swapped selection must invalidate the audit."""
import importlib.util
from pathlib import Path
import pytest

path=Path(__file__).resolve().parents[1]/'scripts/verify_individual.py'
spec=importlib.util.spec_from_file_location('vi',path)
vi=importlib.util.module_from_spec(spec)
spec.loader.exec_module(vi)


def test_saved():
    assert vi.check()>90


@pytest.mark.parametrize('old,new', [('0.22026','0.22025'),('+9.44','-9.44'),('9,994','9,944'),
                                    ('0.17563','0.17463'),('0.0216','0.0016'),('49.5','50.5')])
def test_wrong(old,new):
    tex=(vi.P/'sections/D_individual.tex').read_text()
    assert old in tex
    with pytest.raises(ValueError):
        vi.audit(tex.replace(old,new),(vi.P/'sections/04b_stress_tests.tex').read_text(),
                 {n:vi.data(n) for n in (138,140,142)},(vi.folder(142)/'results.md').read_text())
