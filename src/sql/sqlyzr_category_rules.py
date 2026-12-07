from src.sql.category import Category

ORDERED_TAGS = [
    ["SingleBinExpr", "ArithExpr", "ComplexExpr"],
    ["UnconditionalGroup", "ConditionalGroup"],
    ["UnconditionalJoin", "ConditionalJoin"],
    ["SingleJoin", "MultiJoin"],
    ["SingleWhereExpr", "MultipleWhereExpr"],
]

CATEGORIES: list[list[tuple[str, set[str]]]] = [
    [
        ("s0", {"SingleColumn"}),
        ("s1", {"MultiColumn"}),
        ("s2", {"StarColumn"}),
    ],
    [
        ("s3", {"OrderBy"}),
        ("s4", {"SingleWhereExpr", "SingleBinExpr"}),
        ("s5", {"ArithExpr"}),
        ("s6", {"Aggregate"}),
        ("s7", {"Limit"}),
        ("s8", {"Distinct"}),
        ("s9", {"UnconditionalGroup"}),
        ("s10", {"SingleJoin", "EquiJoin"}),
        ("s10", {"SingleJoin", "NaturalJoin"}),
    ],
    [
        ("s11", {"NonEquiJoin"}),
        ("s12", {"Between"}),
        ("s13", {"UnconditionalJoin", "SingleWhereExpr"}),
        ("s14", {"UnconditionalGroup", "SingleWhereExpr"}),
        ("s15", {"UnconditionalGroup", "UnconditionalJoin"}),
        ("s16", {"ConditionalGroup"}),
        ("s17", {"Like"}),
        ("s18", {"IsNull"}),
        ("s19", {"MultipleWhereExpr"}),
    ],
    [
        ("s20", {"NestOne"}),
        ("s21", {"Compound"}),
        ("s22", {"NestOne", "In"}),
        ("s23", {"NonSimpleJoin", "InnerJoin"}),
        ("s24", {"NonSimpleJoin", "OrderBy"}),
        ("s25", {"NonSimpleJoin", "UnconditionalGroup"}),
        ("s26", {"NonSimpleJoin", "Aggregate"}),
        ("s27", {"MultiJoin"}),
    ],
    [
        ("s28", {"Nested", "UnconditionalGroup"}),
        ("s29", {"Nested", "UnconditionalJoin"}),
        ("s30", {"Nested", "Aggregate"}),
        ("s31", {"NestTwo"}),
        ("s32", {"Case"}),
    ],
    [
        ("s33", {"Compound", "Nested"}),
        ("s34", {"NestMany"}),
        ("s35", {"Cte"}),
        ("s36", {"Window"}),
    ],
]

FALLBACK_CATEGORY = Category(cat="c1000", sub="s100")
