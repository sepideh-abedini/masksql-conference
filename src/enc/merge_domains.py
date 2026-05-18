from natsort import natsort, natsorted

from ut.json_utils import read_json, write_json


def main():
    tables = read_json("domain/tables.json")
    columns = read_json("domain/columns.json")
    literals = read_json("domain/literals.json")
    merged = set()
    for domain in tables, columns, literals:
        merged.update(domain)
    merged = natsorted(list(merged))
    write_json("domain/merged.json", list(merged))


if __name__ == '__main__':
    main()
