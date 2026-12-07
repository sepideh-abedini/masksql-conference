import sys
from argparse import ArgumentParser, Namespace

from rich.console import Console
from rich.markup import escape
from rich.table import Table

from src.cli.command import ConfigCommand
from src.conf.expr_conf_tpl import ExperimentConfig
from src.env import env
from src.pipeline.pipe_factory import PipelineFactory
from src.pipeline.pipes.llm.batch_prompt_stage import BatchPromptStage
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.stage.stage_factory import StageFactory
from src.store.conf_idx import ConfigIdx
from src.utils.json_utils import read_json

PROMPT_STAGES = (PromptStage, BatchPromptStage)


class DryRun(ConfigCommand):
    name = "dry-run"
    help = "Show the experiment config and stages"
    config_required = True

    def __init__(self, args: Namespace):
        super().__init__(args)
        template = self.template()
        idx = ConfigIdx(template_idx=template.idx, index=0)
        x = template.grid.x[0]
        self.conf = ExperimentConfig(idx=idx, x=x, dp_ids=[], **template.static.model_dump())

    @classmethod
    def add_arguments(cls, parser: ArgumentParser):
        cls.add_config(parser)
        parser.add_argument("-l", "--limit", type=int, help="Number of questions")
        parser.add_argument("-s", "--start", type=int, help="Index of the first question")

    def question_count(self) -> int:
        questions = read_json(self.conf.questions_path)
        remaining = max(len(questions) - env.start, 0)
        return min(env.limit, remaining)

    def rerun_stage(self) -> str:
        if env.override_stage == sys.maxsize:
            return "all cached"
        return str(env.override_stage)

    def settings(self) -> Table:
        conf = self.conf
        models = conf.models
        table = Table(title="Experiment config", show_header=False)
        table.add_row("Experiment ID", conf.idx.template_idx)
        table.add_row("Config", self.config)
        table.add_row("Pipeline", conf.pipe)
        table.add_row("Dataset", conf.ds)
        table.add_row("Questions", f"{self.question_count()} (start {env.start})")
        table.add_row("Rerun from stage", self.rerun_stage())
        table.add_row("Masking", conf.masking)
        table.add_row("Gold links", str(conf.gold))
        table.add_row("Schema padding", str(conf.pad))
        table.add_row("Privacy attacks", str(conf.attacks))
        table.add_row("Linking model", models.linking)
        table.add_row("Schema linking model", models.schema_linking)
        table.add_row("SQL model", models.sql_gen)
        table.add_row("Repair model", models.repair)
        table.add_row("Attack model", models.attack)
        table.add_row("Schema pool", f"{conf.schema_options} schemas, attacker sees {conf.schema_options_limit}")
        table.add_row("Batch size", str(conf.batch_size))
        table.add_row("Databases", conf.database_dir)
        return table

    def expand(self, stage: type) -> list[type]:
        if not issubclass(stage, StageFactory):
            return [stage]
        factory = stage(self.conf)
        instances = factory.create()
        return [type(instance) for instance in instances]

    def stage_model(self, stage: type) -> str:
        if not issubclass(stage, PROMPT_STAGES):
            return ""
        instance = stage(self.conf)
        return instance.model

    def stages(self) -> Table:
        factory = PipelineFactory()
        table = Table(title="MaskSQL pipeline stages")
        table.add_column("#", justify="right")
        table.add_column("Stage")
        table.add_column("Model")
        stages = []
        for stage in factory.get_stages(self.conf.pipe):
            stages.extend(self.expand(stage))
        for i, stage in enumerate(stages):
            table.add_row(str(i), escape(stage.__name__), self.stage_model(stage))
        return table

    def run(self):
        console = Console()
        console.print(self.settings())
        console.print(self.stages())
