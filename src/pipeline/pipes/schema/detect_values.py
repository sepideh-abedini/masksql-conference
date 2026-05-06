class DetectValues(PromptProcessor):
    def _process_output(self, row, output):
        obj = extract_object(output)
        if obj is None:
            obj = []
        elif isinstance(obj, str):
            obj = eval(obj)
        refined = []
        for item in obj:
            if not isinstance(item, str):
                item = str(item)
            refined.append(item)
        print(refined)
        return refined

    def _get_prompt(self, row):
        schema_items = row['schema_items']
        question = row['question']
        return DETECT_VALUES_PROMPT_V3.format(question=question, schema_items=schema_items)
        # values = row["sql_values"]
        # return DETECT_VALUES_PROMPT_V3_TMP.format(question=question, schema_items=schema_items, values=values)
