from pydantic import model_validator, model_serializer

from src.store.conf_idx import ConfigIdx

type InputDataIdx = str


class DatapointIdx(ConfigIdx):
    input_idx: InputDataIdx

    @model_validator(mode="before")
    @classmethod
    def deserialize_from_string(cls, data: any) -> any:
        if isinstance(data, str):
            try:
                template_idx, index, input_idx = data.split(":", 2)
                return {"template_idx": template_idx, "index": index, "input_idx": input_idx}
            except ValueError:
                raise ValueError(
                    "Input string must be in the format 'x:y'"
                )
        return data

    @model_serializer
    def serialize_to_string(self) -> str:
        return f"{self.template_idx}:{self.index}:{self.input_idx}"

    def __str__(self):
        return self.serialize_to_string()

    def conf(self) -> ConfigIdx:
        return super()
