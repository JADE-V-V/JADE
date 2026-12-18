from __future__ import annotations

from importlib.resources import as_file, files
from unittest.mock import MagicMock, call

import pandas as pd
import pytest

import tests.dummy_structure
from jade import resources
from jade.config.atlas_config import ConfigAtlasProcessor
from jade.post.atlas_processor import AtlasProcessor
from jade.post.excel_processor import ExcelProcessor
from jade.resources import default_cfg

ROOT_RAW = files(tests.dummy_structure).joinpath("raw_data")


class TestAtlasProcessor:
    @pytest.mark.parametrize("benchmark", ["Sphere", "SphereSDDR", "Oktavian"])
    def test_expanded_plot_case_order_across_libraries(self, benchmark, monkeypatch):
        config_path = files(default_cfg).joinpath(
            f"benchmarks_pp/atlas/{benchmark}.yaml"
        )
        with as_file(config_path) as file:
            cfg = ConfigAtlasProcessor.from_yaml(file)
        cfg.plots = cfg.plots[:1]
        cfg.plots[0].expand_runs = True
        cfg.plots[0].select_runs = None

        prefix = benchmark
        first_cases = [f"{prefix}_M400", f"{prefix}_1002_H-2"]
        second_cases = [
            f"{prefix}_26056_Fe-56",
            f"{prefix}_1001_H-1",
            f"{prefix}_M101",
            f"{prefix}_1002_H-2",
        ]
        results = iter(
            [pd.DataFrame({"Case": first_cases}), pd.DataFrame({"Case": second_cases})]
        )
        monkeypatch.setattr(
            ExcelProcessor, "_get_table_df", lambda *args, **kwargs: next(results)
        )
        atlas = MagicMock()
        monkeypatch.setattr("jade.post.atlas_processor.Atlas", lambda *args: atlas)
        processor = AtlasProcessor(
            "", "", cfg, [("mcnp", "lib1"), ("mcnp", "lib2")], ""
        )
        generate_plot = MagicMock()
        monkeypatch.setattr(processor, "_generate_plot", generate_plot)

        processor.process()

        if benchmark == "Oktavian":
            expected = first_cases + second_cases[:-1]
        else:
            expected = [
                f"{prefix}_1001_H-1",
                f"{prefix}_1002_H-2",
                f"{prefix}_26056_Fe-56",
                f"{prefix}_M101",
                f"{prefix}_M400",
            ]
        assert atlas.doc.add_heading.call_args_list == [
            call(cfg.plots[0].name, level=1),
            *(call(case, level=2) for case in expected),
        ]
        data_by_case = {
            plot_call.args[0].name.removeprefix(
                f"{cfg.plots[0].name} "
            ): plot_call.args[1]
            for plot_call in generate_plot.call_args_list
        }
        assert [tag for tag, _ in data_by_case[f"{prefix}_1002_H-2"]] == [
            "mcnp - lib1",
            "mcnp - lib2",
        ]

    def test_sphere(self, tmpdir):
        with as_file(
            files(default_cfg).joinpath("benchmarks_pp/atlas/Sphere.yaml")
        ) as file:
            cfg = ConfigAtlasProcessor.from_yaml(file)

        word_template_path = files(resources).joinpath("atlas_template.docx")

        codelibs = [("mcnp", "ENDFB-VIII.0"), ("mcnp", "FENDL 3.2c")]
        processor = AtlasProcessor(ROOT_RAW, tmpdir, cfg, codelibs, word_template_path)
        processor.process()

    def test_oktavian(self, tmpdir):
        with as_file(
            files(default_cfg).joinpath("benchmarks_pp/atlas/Oktavian.yaml")
        ) as file:
            cfg = ConfigAtlasProcessor.from_yaml(file)

        word_template_path = files(resources).joinpath("atlas_template.docx")

        codelibs = [("exp", "exp"), ("mcnp", "ENDFB-VIII.0"), ("mcnp", "FENDL 3.2c")]
        processor = AtlasProcessor(ROOT_RAW, tmpdir, cfg, codelibs, word_template_path)
        processor.process()

    def test_iter1d(self, tmpdir):
        with as_file(
            files(default_cfg).joinpath("benchmarks_pp/atlas/ITER_1D.yaml")
        ) as file:
            cfg = ConfigAtlasProcessor.from_yaml(file)

        word_template_path = files(resources).joinpath("atlas_template.docx")
        codelibs = [("mcnp", "ENDFB-VIII.0"), ("mcnp", "FENDL 3.2c")]
        processor = AtlasProcessor(ROOT_RAW, tmpdir, cfg, codelibs, word_template_path)
        processor.process()

    def test_TiaraBC(self, tmpdir):
        with as_file(
            files(default_cfg).joinpath("benchmarks_pp/atlas/Tiara-BC.yaml")
        ) as file:
            cfg = ConfigAtlasProcessor.from_yaml(file)

        word_template_path = files(resources).joinpath("atlas_template.docx")
        codelibs = [("exp", "exp"), ("mcnp", "FENDL 3.2c")]
        processor = AtlasProcessor(ROOT_RAW, tmpdir, cfg, codelibs, word_template_path)
        processor.process()

    def test_TiaraBS(self, tmpdir):
        with as_file(
            files(default_cfg).joinpath("benchmarks_pp/atlas/Tiara-BS.yaml")
        ) as file:
            cfg = ConfigAtlasProcessor.from_yaml(file)

        word_template_path = files(resources).joinpath("atlas_template.docx")
        codelibs = [("exp", "exp"), ("mcnp", "FENDL 3.2c")]
        processor = AtlasProcessor(ROOT_RAW, tmpdir, cfg, codelibs, word_template_path)
        processor.process()

    def test_SphereSDDR(self, tmpdir):
        with as_file(
            files(default_cfg).joinpath("benchmarks_pp/atlas/SphereSDDR.yaml")
        ) as file:
            cfg = ConfigAtlasProcessor.from_yaml(file)

        word_template_path = files(resources).joinpath("atlas_template.docx")
        codelibs = [("d1s", "lib 1"), ("d1s", "lib 2")]
        processor = AtlasProcessor(ROOT_RAW, tmpdir, cfg, codelibs, word_template_path)
        processor.process()

    def test_TiaraFC(self, tmpdir):
        with as_file(
            files(default_cfg).joinpath("benchmarks_pp/atlas/Tiara-FC.yaml")
        ) as file:
            cfg = ConfigAtlasProcessor.from_yaml(file)

        word_template_path = files(resources).joinpath("atlas_template.docx")
        codelibs = [("exp", "exp"), ("mcnp", "FENDL 3.2c")]
        processor = AtlasProcessor(ROOT_RAW, tmpdir, cfg, codelibs, word_template_path)
        processor.process()

    def test_FNS_TOF(self, tmpdir):
        with as_file(
            files(default_cfg).joinpath("benchmarks_pp/atlas/FNS-TOF.yaml")
        ) as file:
            cfg = ConfigAtlasProcessor.from_yaml(file)

        word_template_path = files(resources).joinpath("atlas_template.docx")
        codelibs = [("exp", "exp"), ("mcnp", "FENDL 3.2c")]
        processor = AtlasProcessor(ROOT_RAW, tmpdir, cfg, codelibs, word_template_path)
        processor.process()

    def test_WCLL(self, tmpdir):
        with as_file(
            files(default_cfg).joinpath("benchmarks_pp/atlas/WCLL_TBM_1D.yaml")
        ) as file:
            cfg = ConfigAtlasProcessor.from_yaml(file)

        word_template_path = files(resources).joinpath("atlas_template.docx")
        codelibs = [("mcnp", "FENDL 3.2c"), ("mcnp", "ENDFB-VIII.0")]
        processor = AtlasProcessor(ROOT_RAW, tmpdir, cfg, codelibs, word_template_path)
        processor.process()

    def test_ITER_Cyl_SDDR(self, tmpdir):
        with as_file(
            files(default_cfg).joinpath("benchmarks_pp/atlas/ITER_Cyl_SDDR.yaml")
        ) as file:
            cfg = ConfigAtlasProcessor.from_yaml(file)

        word_template_path = files(resources).joinpath("atlas_template.docx")
        codelibs = [("d1s", "lib 1"), ("d1s", "lib 2")]
        processor = AtlasProcessor(ROOT_RAW, tmpdir, cfg, codelibs, word_template_path)
        processor.process()

    def test_Simple_Tokamak(self, tmpdir):
        with as_file(
            files(default_cfg).joinpath("benchmarks_pp/atlas/Simple_Tokamak.yaml")
        ) as file:
            cfg = ConfigAtlasProcessor.from_yaml(file)

        word_template_path = files(resources).joinpath("atlas_template.docx")
        codelibs = [("mcnp", "FENDL 3.2c"), ("mcnp", "ENDFB-VIII.0")]
        processor = AtlasProcessor(ROOT_RAW, tmpdir, cfg, codelibs, word_template_path)
        processor.process()

    def test_TUD_W(self, tmpdir):
        with as_file(
            files(default_cfg).joinpath("benchmarks_pp/atlas/TUD-W.yaml")
        ) as file:
            cfg = ConfigAtlasProcessor.from_yaml(file)

        word_template_path = files(resources).joinpath("atlas_template.docx")
        codelibs = [("exp", "exp"), ("openmc", "FENDL 3.1d"), ("mcnp", "FENDL 3.1d")]
        processor = AtlasProcessor(ROOT_RAW, tmpdir, cfg, codelibs, word_template_path)
        processor.process()

    def test_ASPIS_Fe88(self, tmpdir):
        with as_file(
            files(default_cfg).joinpath("benchmarks_pp/atlas/ASPIS-Fe88.yaml")
        ) as file:
            cfg = ConfigAtlasProcessor.from_yaml(file)

        word_template_path = files(resources).joinpath("atlas_template.docx")
        codelibs = [("exp", "exp"), ("mcnp", "FENDL 3.2c"), ("mcnp", "FENDL 3.1d")]
        processor = AtlasProcessor(ROOT_RAW, tmpdir, cfg, codelibs, word_template_path)
        processor.process()

    def test_TUD_FNG(self, tmpdir):
        with as_file(
            files(default_cfg).joinpath("benchmarks_pp/atlas/TUD-FNG.yaml")
        ) as file:
            cfg = ConfigAtlasProcessor.from_yaml(file)

        word_template_path = files(resources).joinpath("atlas_template.docx")
        codelibs = [("exp", "exp"), ("mcnp", "FENDL 3.1d"), ("mcnp", "FENDL 3.2c")]
        processor = AtlasProcessor(ROOT_RAW, tmpdir, cfg, codelibs, word_template_path)
        processor.process()

    def test_FNG_SiC(self, tmpdir):
        with as_file(
            files(default_cfg).joinpath("benchmarks_pp/atlas/FNG-SiC.yaml")
        ) as file:
            cfg = ConfigAtlasProcessor.from_yaml(file)

        word_template_path = files(resources).joinpath("atlas_template.docx")
        codelibs = [("exp", "exp"), ("mcnp", "FENDL 3.2c"), ("mcnp", "JEFF 3.3")]
        processor = AtlasProcessor(ROOT_RAW, tmpdir, cfg, codelibs, word_template_path)
        processor.process()

    def test_FNG_W(self, tmpdir):
        with as_file(
            files(default_cfg).joinpath("benchmarks_pp/atlas/FNG-W.yaml")
        ) as file:
            cfg = ConfigAtlasProcessor.from_yaml(file)

        word_template_path = files(resources).joinpath("atlas_template.docx")
        codelibs = [("exp", "exp"), ("mcnp", "FENDL 2.1c")]
        processor = AtlasProcessor(ROOT_RAW, tmpdir, cfg, codelibs, word_template_path)
        processor.process()

    def test_FNG_SS(self, tmpdir):
        with as_file(
            files(default_cfg).joinpath("benchmarks_pp/atlas/FNG-SS.yaml")
        ) as file:
            cfg = ConfigAtlasProcessor.from_yaml(file)

        word_template_path = files(resources).joinpath("atlas_template.docx")
        codelibs = [("exp", "exp"), ("mcnp", "JEFF 3.3")]
        processor = AtlasProcessor(ROOT_RAW, tmpdir, cfg, codelibs, word_template_path)
        processor.process()

    def test_FNG_HCPB(self, tmpdir):
        with as_file(
            files(default_cfg).joinpath("benchmarks_pp/atlas/FNG-HCPB.yaml")
        ) as file:
            cfg = ConfigAtlasProcessor.from_yaml(file)

        word_template_path = files(resources).joinpath("atlas_template.docx")
        codelibs = [("exp", "exp"), ("mcnp", "JEFF 3.3")]
        processor = AtlasProcessor(ROOT_RAW, tmpdir, cfg, codelibs, word_template_path)
        processor.process()

    def test_FNG_BKT(self, tmpdir):
        with as_file(
            files(default_cfg).joinpath("benchmarks_pp/atlas/FNG-BKT.yaml")
        ) as file:
            cfg = ConfigAtlasProcessor.from_yaml(file)

        word_template_path = files(resources).joinpath("atlas_template.docx")
        codelibs = [("exp", "exp"), ("mcnp", "JEFF 3.3")]
        processor = AtlasProcessor(ROOT_RAW, tmpdir, cfg, codelibs, word_template_path)
        processor.process()

    def test_FNG_SDDR(self, tmpdir):
        with as_file(
            files(default_cfg).joinpath("benchmarks_pp/atlas/FNG-SDDR.yaml")
        ) as file:
            cfg = ConfigAtlasProcessor.from_yaml(file)

        word_template_path = files(resources).joinpath("atlas_template.docx")
        codelibs = [("exp", "exp"), ("d1s", "lib 2")]
        processor = AtlasProcessor(ROOT_RAW, tmpdir, cfg, codelibs, word_template_path)
        processor.process()

    def test_TUD_Fe(self, tmpdir):
        with as_file(
            files(default_cfg).joinpath("benchmarks_pp/atlas/TUD-Fe.yaml")
        ) as file:
            cfg = ConfigAtlasProcessor.from_yaml(file)

        word_template_path = files(resources).joinpath("atlas_template.docx")
        codelibs = [("exp", "exp"), ("mcnp", "FENDL 3.1d")]
        processor = AtlasProcessor(ROOT_RAW, tmpdir, cfg, codelibs, word_template_path)
        processor.process()

    def test_IPPEDT(self, tmpdir):
        with as_file(
            files(default_cfg).joinpath("benchmarks_pp/atlas/IPPE-DT.yaml")
        ) as file:
            cfg = ConfigAtlasProcessor.from_yaml(file)

        word_template_path = files(resources).joinpath("atlas_template.docx")

        codelibs = [("exp", "exp"), ("mcnp", "FENDL 3.2c")]
        processor = AtlasProcessor(ROOT_RAW, tmpdir, cfg, codelibs, word_template_path)
        processor.process()

    def test_ASPIS_PCA_Replica(self, tmpdir):
        with as_file(
            files(default_cfg).joinpath("benchmarks_pp/atlas/ASPIS-PCA-Replica.yaml")
        ) as file:
            cfg = ConfigAtlasProcessor.from_yaml(file)

        word_template_path = files(resources).joinpath("atlas_template.docx")
        codelibs = [("exp", "exp"), ("mcnp", "FENDL 3.2c")]
        processor = AtlasProcessor(ROOT_RAW, tmpdir, cfg, codelibs, word_template_path)
        processor.process()

    def test_IPPECF(self, tmpdir):
        with as_file(
            files(default_cfg).joinpath("benchmarks_pp/atlas/IPPE-CF.yaml")
        ) as file:
            cfg = ConfigAtlasProcessor.from_yaml(file)

        word_template_path = files(resources).joinpath("atlas_template.docx")

        codelibs = [("exp", "exp"), ("mcnp", "FENDL 3.2c")]
        processor = AtlasProcessor(ROOT_RAW, tmpdir, cfg, codelibs, word_template_path)
        processor.process()

    def test_C_model(self, tmpdir):
        with as_file(
            files(default_cfg).joinpath("benchmarks_pp/atlas/C-Model.yaml")
        ) as file:
            cfg = ConfigAtlasProcessor.from_yaml(file)

        word_template_path = files(resources).joinpath("atlas_template.docx")
        codelibs = [("mcnp", "FENDL 3.2c"), ("mcnp", "ENDFB-VIII.0")]
        processor = AtlasProcessor(ROOT_RAW, tmpdir, cfg, codelibs, word_template_path)
        processor.process()

    def test_RCR_SS(self, tmpdir):
        with as_file(
            files(default_cfg).joinpath("benchmarks_pp/atlas/RCR-SS.yaml")
        ) as file:
            cfg = ConfigAtlasProcessor.from_yaml(file)

        word_template_path = files(resources).joinpath("atlas_template.docx")
        codelibs = [("exp", "exp"), ("mcnp", "FENDL 3.2c")]
        processor = AtlasProcessor(ROOT_RAW, tmpdir, cfg, codelibs, word_template_path)
        processor.process()

    def test_RCR_Sphere(self, tmpdir):
        with as_file(
            files(default_cfg).joinpath("benchmarks_pp/atlas/RCR-Sphere.yaml")
        ) as file:
            cfg = ConfigAtlasProcessor.from_yaml(file)

        word_template_path = files(resources).joinpath("atlas_template.docx")
        codelibs = [("exp", "exp"), ("mcnp", "FENDL 3.2c")]
        processor = AtlasProcessor(ROOT_RAW, tmpdir, cfg, codelibs, word_template_path)
        processor.process()

    def test_ISIS_800MeV_C(self, tmpdir):
        with as_file(
            files(default_cfg).joinpath("benchmarks_pp/atlas/ISIS-800MeV-C.yaml")
        ) as file:
            cfg = ConfigAtlasProcessor.from_yaml(file)

        word_template_path = files(resources).joinpath("atlas_template.docx")
        codelibs = [("exp", "exp"), ("mcnp", "FENDL 3.2c")]
        processor = AtlasProcessor(ROOT_RAW, tmpdir, cfg, codelibs, word_template_path)
        processor.process()

    def test_ALARM_CF_LAB(self, tmpdir):
        with as_file(
            files(default_cfg).joinpath("benchmarks_pp/atlas/ALARM-CF-LAB.yaml")
        ) as file:
            cfg = ConfigAtlasProcessor.from_yaml(file)

        word_template_path = files(resources).joinpath("atlas_template.docx")
        codelibs = [("exp", "exp"), ("mcnp", "FENDL 3.2c"), ("openmc", "FENDL 3.2b")]
        processor = AtlasProcessor(ROOT_RAW, tmpdir, cfg, codelibs, word_template_path)
        processor.process()
