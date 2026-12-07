from litellm.integrations.custom_logger import CustomLogger


class RequestLogger(CustomLogger):
    @staticmethod
    def log(status, kwargs):
        info = kwargs.get("standard_logging_object") or {}
        print(
            f"{status} model={info.get('model')} "
            f"group={info.get('model_group')} "
            f"api_base={info.get('api_base')} "
            f"provider={info.get('custom_llm_provider')}",
            flush=True,
        )

    async def async_log_success_event(self, kwargs, response_obj, start_time, end_time):
        self.log("OK", kwargs)

    async def async_log_failure_event(self, kwargs, response_obj, start_time, end_time):
        self.log("FAILED", kwargs)


handler = RequestLogger()
