from src.pipeline.pipes.utils.readonly_stage import ReadonlyStage
from src.store.dp_repo import Datapoint


class PrintDatapoint(ReadonlyStage):

    async def read(self, d: Datapoint):
        print(d.idx.input_idx, d.input.db_id, d.state.slm_db_id)
        print(d.input.question)
        print(d.state.scrambled_links)
        question = d.input.question
        print(question)
        scrambled_links = d.state.scrambled_links
        symbolic_question = d.state.symbolic_question
        for s, t in scrambled_links.items():
            symbolic_question = symbolic_question.replace(s, t)
        print(d.state.symbolic_question)
        print(symbolic_question)
        print("-" * 10)
