from pydantic import BaseModel, ConfigDict, Field, field_validator


class CentralBankStatementRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    currency: str
    statement_text: str = Field(min_length=20, max_length=100_000)
    current_rate: float = Field(ge=-5, le=100)
    rate_decision: str

    @field_validator("currency")
    @classmethod
    def currency_upper(cls, value: str) -> str:
        value = value.upper()
        if value not in {"USD", "EUR", "GBP", "JPY", "AUD", "NZD", "CAD", "CHF"}:
            raise ValueError("Unsupported currency")
        return value

    @field_validator("rate_decision")
    @classmethod
    def valid_decision(cls, value: str) -> str:
        value = value.lower()
        if value not in {"hike", "hold", "cut"}:
            raise ValueError("rate_decision must be hike, hold or cut")
        return value


class PairAnalysisRequest(BaseModel):
    pair_data: dict = Field(max_length=40)
    base_data: dict = Field(max_length=40)
    quote_data: dict = Field(max_length=40)


class XauAnalysisRequest(BaseModel):
    pair_data: dict = Field(max_length=40)
    xau_data: dict = Field(max_length=40)
    usd_data: dict = Field(max_length=40)
