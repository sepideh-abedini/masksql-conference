from sqlglot import parse_one

sql = "SELECT `immunizations`.`code`, `patients`.`patient`, (2026 - STRFTIME('%Y', `patients`.`birthdate`)) AS `age` FROM `immunizations` JOIN `observations` ON `immunizations`.`patient` = `observations`.`patient` JOIN `patients` ON `observations`.`patient` = `patients`.`patient` WHERE `observations`.`value` < 10"
ast = parse_one(sql, read="sqlite")

print(ast.sql())
