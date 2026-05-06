

class LinkValues(PromptProcessor):
    def _process_output(self, row, output):
        obj = extract_object(output)
        print(obj)
        if obj is None:
            row['value_links_raw'] = output
            return dict()
        elif isinstance(obj, str):
            obj = eval(obj)
        print(obj)
        return obj

    def _get_prompt(self, row):
        schema_items = row['schema_items']
        question = row['question']
        values = row['values']
        columns = list(map(lambda x: x.split(":")[1], schema_items))
        return VALUE_LINKING_PROMPT_V1_TMP.format(question=question, values=values, columns=columns)

