import sqlglot
import sqlglot.expressions as exp
from natsort import natsorted

from src.sql.category import Category
from src.sql.sqlyzr_category_rules import CATEGORIES, FALLBACK_CATEGORY, ORDERED_TAGS

SIMPLE_NODES = (exp.Column, exp.Literal, exp.Identifier, exp.Star, exp.Null, exp.Boolean)
ARITH_NODES = (exp.Add, exp.Sub, exp.Mul, exp.Div, exp.Mod)
JOIN_MODIFIERS = ("kind", "side", "method")
NEST_TAGS = {2: "NestOne", 3: "NestTwo"}
MANY_NEST = 4
KEYWORD_NODES = {
    "OrderBy": exp.Order,
    "Limit": exp.Limit,
    "Between": exp.Between,
    "Like": exp.Like,
    "In": exp.In,
    "Compound": (exp.Union, exp.Except, exp.Intersect),
    "Case": exp.Case,
    "Cte": exp.With,
    "Window": exp.Window,
}


def _is_simple(node: exp.Expr) -> bool:
    return isinstance(node, SIMPLE_NODES) or (isinstance(node, exp.Neg) and isinstance(node.this, exp.Literal))


def _operands(node: exp.Expr) -> list[exp.Expr]:
    if isinstance(node, exp.In):
        return [node.this, *node.expressions, *filter(None, [node.args.get("query")])]
    return [node.left, node.right]


def _depth(select: exp.Select) -> int:
    depth, node = 1, select.parent
    while node:
        depth += isinstance(node, exp.Select)
        node = node.parent
    return depth


def _expr_tags(ast: exp.Expr) -> set[str]:
    tags = set()
    for node in ast.find_all(exp.Binary, exp.In, exp.Between):
        if isinstance(node, exp.Between):
            tags.add("ComplexExpr")
        elif isinstance(node, ARITH_NODES):
            tags.add("ArithExpr")
        elif all(_is_simple(operand) for operand in _operands(node)):
            tags.add("SingleBinExpr")
        else:
            tags.add("ComplexExpr")
        if node.find_ancestor(exp.Where) and not isinstance(node, exp.Between):
            tags.add("MultipleWhereExpr" if isinstance(node, exp.Connector) else "SingleWhereExpr")
    return tags


def _join_tags(select: exp.Select) -> set[str]:
    joins = select.args.get("joins") or []
    if not joins:
        return set()
    constraints = [join.args.get("on") or join.args.get("using") for join in joins]
    tags = {"SingleJoin" if len(joins) == 1 else "MultiJoin"}
    tags.add("ConditionalJoin" if any(constraints) else "UnconditionalJoin")
    if not any(constraints):
        tags.add("NaturalJoin")
    for constraint in filter(None, constraints):
        tags.add("EquiJoin" if isinstance(constraint, exp.EQ) else "NonEquiJoin")
    if any(join.args.get(key) for join in joins for key in JOIN_MODIFIERS):
        tags.add("NonSimpleJoin")
    if any(join.args.get("kind") == "INNER" for join in joins):
        tags.add("InnerJoin")
    return tags


def _select_tags(select: exp.Select) -> set[str]:
    tags = _join_tags(select)
    tags.add("MultiColumn" if len(select.expressions) > 1 else "SingleColumn")
    if select.args.get("distinct"):
        tags.add("Distinct")
    if any(isinstance(column.unalias(), exp.Func) for column in select.expressions):
        tags.add("Aggregate")
    if select.args.get("group"):
        tags.add("ConditionalGroup" if select.args.get("having") else "UnconditionalGroup")
    if _depth(select) > 1:
        tags.add("Nested")
    return tags


def _nest_tags(ast: exp.Expr) -> set[str]:
    depths = [_depth(select) for select in ast.find_all(exp.Select, bfs=False)]
    tags = set()
    for index, depth in enumerate(depths):
        end = next((i for i in range(index + 1, len(depths)) if depths[i] <= depth), len(depths))
        peak = max(depths[:end])
        if peak >= MANY_NEST:
            tags.add("NestMany")
        elif peak in NEST_TAGS:
            tags.add(NEST_TAGS[peak])
    return tags


def extract_tags(ast: exp.Expr) -> set[str]:
    tags = _expr_tags(ast) | _nest_tags(ast)
    for select in ast.find_all(exp.Select):
        tags |= _select_tags(select)
    for tag, node_types in KEYWORD_NODES.items():
        if ast.find(node_types):
            tags.add(tag)
    if any(isinstance(node.right, exp.Null) for node in ast.find_all(exp.Is)):
        tags.add("IsNull")
    if ast.find(exp.Star):
        tags.add("StarColumn")
    for chain in ORDERED_TAGS:
        top = max((i for i, tag in enumerate(chain) if tag in tags), default=None)
        if top is not None:
            tags.update(chain[: top + 1])
    return tags


class SqlyzrCategoryAssigner:
    def assign(self, sql: str) -> Category:
        try:
            ast = sqlglot.parse_one(sql, dialect="sqlite")
        except sqlglot.errors.ParseError:
            return FALLBACK_CATEGORY

        tags = extract_tags(ast)
        for rank, subs in reversed(list(enumerate(CATEGORIES, start=1))):
            matched = [name for name, required in subs if required <= tags]
            if matched:
                return Category(cat=f"c{rank}", sub=natsorted(matched)[-1])

        return FALLBACK_CATEGORY
