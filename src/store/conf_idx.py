from pydantic import BaseModel, model_validator, model_serializer

type TemplateIdx = str


class ConfigIdx(BaseModel):
    template_idx: TemplateIdx
    index: int

    @model_validator(mode="before")
    @classmethod
    def deserialize_from_string(cls, data: any) -> any:
        if isinstance(data, str):
            try:
                template_idx, index = data.split(":", 1)
                return {"template_idx": template_idx, "index": index}
            except ValueError:
                raise ValueError(
                    "Input string must be in the format 'x:y'"
                )
        return data

    @model_serializer
    def serialize_to_string(self) -> str:
        return f"{self.template_idx}:{self.index}"

    def __str__(self):
        return self.serialize_to_string()
