from src.scores.metric import Metric
from src.sql.sqlyzr_category_assigner import SqlyzrCategoryAssigner
from src.store.dp_repo_new import Datapoint


class QueryCategory(Metric):
    numeric = False
    gold = True

    def __init__(self):
        super().__init__()
        self.assigner = SqlyzrCategoryAssigner()

    def _calc_internal(self, dp: Datapoint) -> str:
        category = self.assigner.assign(dp.input.query)
        return category.cat
